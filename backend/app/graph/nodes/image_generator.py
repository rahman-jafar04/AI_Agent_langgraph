import os
import requests
import urllib.parse
from app.graph.state.state import WorkflowState, GeneratedImage
from app.core.config import settings

def image_generator_node(state: WorkflowState) -> dict:
    prompts = state.get("image_prompts", [])
    generated_images = []
    
    if not settings.OPENAI_API_KEY:
        for idx, prompt in enumerate(prompts):
            # Encode prompt for URL safety
            encoded_prompt = urllib.parse.quote(prompt)
            # Use pollinations.ai (Free, no-key Stable Diffusion image generator API)
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={idx + 42}"
            
            generated_images.append({
                "url": url,
                "prompt": prompt,
                "selected": True # Ensure it gets selected by default for auto-publishing
            })
        return {"generated_images": generated_images}
        
    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    for prompt in prompts:
        try:
            response = requests.post(
                "https://api.openai.com/v1/images/generations",
                headers=headers,
                json={
                    "model": "dall-e-3",
                    "prompt": prompt,
                    "n": 1,
                    "size": "1024x1024"
                },
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            image_url = data["data"][0]["url"]
            generated_images.append({
                "url": image_url,
                "prompt": prompt,
                "selected": True # Select the first generated image by default for auto-publishing
            })
        except Exception as e:
            generated_images.append({
                "url": f"https://via.placeholder.com/1024x1024?text=Failed+Generation",
                "prompt": prompt,
                "selected": False
            })
            
    return {"generated_images": generated_images}
