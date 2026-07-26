from app.graph.state.state import WorkflowState
from app.core.config import settings
import logging
import os
import requests
import tweepy

logger = logging.getLogger(__name__)

def publisher_node(state: WorkflowState) -> dict:
    if state.get("approval_status") != "approved":
        return {"publishing_status": "skipped_not_approved"}
        
    captions = state.get("captions", [])
    selected_images = [img for img in state.get("generated_images", [])]
    
    # Use the first image if available, else None
    image_url = selected_images[0]["url"] if selected_images else None
    
    target_platforms = [p.lower() for p in state.get("platforms", [])]
    
    has_instagram = bool(
        ("instagram" in target_platforms or "facebook" in target_platforms) and
        settings.FACEBOOK_PAGE_ACCESS_TOKEN and 
        settings.INSTAGRAM_ACCOUNT_ID
    )
    has_twitter = bool(
        ("x" in target_platforms or "twitter" in target_platforms) and
        settings.TWITTER_CONSUMER_KEY and 
        settings.TWITTER_CONSUMER_SECRET and 
        settings.TWITTER_ACCESS_TOKEN and 
        settings.TWITTER_ACCESS_TOKEN_SECRET
    )
                       
    if not has_instagram and not has_twitter:
        logger.info("Mock publishing to platforms...")
        for caption in captions:
            logger.info(f"Published to {caption['platform']}: {caption['caption']}")
        return {"publishing_status": "published_mock"}
        
    instagram_success = False
    twitter_success = False
    
    # --- Instagram Publishing ---
    if has_instagram:
        logger.info("Starting real Instagram publishing...")
        access_token = settings.FACEBOOK_PAGE_ACCESS_TOKEN
        ig_user_id = settings.INSTAGRAM_ACCOUNT_ID
        
        # We'll publish the first Instagram caption we find
        ig_caption = next((c["caption"] for c in captions if c["platform"].lower() == "instagram"), "Here is our latest update!")
        
        if not image_url:
            logger.error("No image available to publish to Instagram. Instagram requires an image.")
        else:
            try:
                # Step 1: Create media container
                container_url = f"https://graph.facebook.com/v19.0/{ig_user_id}/media"
                payload = {
                    "image_url": image_url,
                    "caption": ig_caption,
                    "access_token": access_token
                }
                res1 = requests.post(container_url, data=payload, timeout=15)
                res1.raise_for_status()
                creation_id = res1.json().get("id")
                
                if not creation_id:
                    raise ValueError("Failed to get creation_id from Facebook API")
                    
                # Step 2: Publish media container
                publish_url = f"https://graph.facebook.com/v19.0/{ig_user_id}/media_publish"
                payload2 = {
                    "creation_id": creation_id,
                    "access_token": access_token
                }
                res2 = requests.post(publish_url, data=payload2, timeout=15)
                res2.raise_for_status()
                
                logger.info(f"Successfully published to Instagram! ID: {res2.json().get('id')}")
                instagram_success = True
            except Exception as e:
                logger.error(f"Failed to publish to Instagram: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    logger.error(f"Response: {e.response.text}")

    # --- Twitter/X Publishing ---
    if has_twitter:
        logger.info("Starting real Twitter/X publishing...")
        # We'll publish the first Twitter/X caption we find
        twitter_caption = next((c["caption"] for c in captions if c["platform"].lower() in ["x", "twitter"]), "Here is our latest update!")
        
        media_ids = []
        temp_path = None
        if image_url:
            try:
                logger.info(f"Downloading image for Twitter from: {image_url}")
                img_response = requests.get(image_url, timeout=15)
                if img_response.status_code == 200:
                    temp_path = os.path.join(os.getcwd(), "temp_twitter_upload.jpg")
                    with open(temp_path, "wb") as f:
                        f.write(img_response.content)
                    
                    auth = tweepy.OAuth1UserHandler(
                        settings.TWITTER_CONSUMER_KEY,
                        settings.TWITTER_CONSUMER_SECRET,
                        settings.TWITTER_ACCESS_TOKEN,
                        settings.TWITTER_ACCESS_TOKEN_SECRET
                    )
                    api_v1 = tweepy.API(auth)
                    logger.info("Uploading media to Twitter...")
                    media = api_v1.media_upload(filename=temp_path)
                    media_ids = [media.media_id]
                    logger.info(f"Successfully uploaded media to Twitter. Media ID: {media.media_id}")
            except Exception as media_err:
                logger.error(f"Failed to upload media to Twitter: {media_err}")
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except Exception:
                        pass
        
        try:
            logger.info("Publishing tweet to X/Twitter...")
            client = tweepy.Client(
                consumer_key=settings.TWITTER_CONSUMER_KEY,
                consumer_secret=settings.TWITTER_CONSUMER_SECRET,
                access_token=settings.TWITTER_ACCESS_TOKEN,
                access_token_secret=settings.TWITTER_ACCESS_TOKEN_SECRET
            )
            
            if media_ids:
                res_tw = client.create_tweet(text=twitter_caption, media_ids=media_ids)
            else:
                res_tw = client.create_tweet(text=twitter_caption)
                
            logger.info(f"Successfully published to X/Twitter! Tweet ID: {res_tw}")
            twitter_success = True
        except Exception as e:
            logger.error(f"Failed to publish to X/Twitter: {e}")

    # Determine overall status
    if (has_instagram and instagram_success) or (has_twitter and twitter_success):
        return {"publishing_status": "published"}
    else:
        return {"publishing_status": "failed"}
