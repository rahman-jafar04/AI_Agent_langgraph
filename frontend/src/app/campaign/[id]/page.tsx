"use client";
 
import { useEffect, useState } from "react";
import axios from "axios";
import { useParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";

export default function CampaignDetail() {
  const params = useParams();
  const [campaign, setCampaign] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  
  const [feedback, setFeedback] = useState("");
  const [showRejectForm, setShowRejectForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!params.id) return;
    
    const fetchCampaign = async () => {
      try {
        const response = await axios.get(`http://127.0.0.1:8000/api/v1/campaigns/${params.id}`);
        setCampaign(response.data);
      } catch (error) {
        console.error("Failed to fetch campaign details:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchCampaign();

    // Poll every 2 seconds if status is "generating" (active creation) or "approved" (active publishing)
    let interval: NodeJS.Timeout;
    const currentStatus = campaign?.status;
    if (currentStatus === "generating" || currentStatus === "approved") {
      interval = setInterval(fetchCampaign, 2000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [params.id, campaign?.status]);

  const handleApproval = async (approved: boolean) => {
    setSubmitting(true);
    try {
      await axios.post(`http://127.0.0.1:8000/api/v1/workflow/${params.id}/approve`, {
        approved,
        feedback: approved ? "" : feedback
      });
      
      // Fetch updated details immediately
      const response = await axios.get(`http://127.0.0.1:8000/api/v1/campaigns/${params.id}`);
      setCampaign(response.data);
      setShowRejectForm(false);
      setFeedback("");
    } catch (error) {
      console.error("Failed to submit approval decision:", error);
      alert("Error submitting decision. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <div className="p-8 text-white">Loading campaign details...</div>;
  }

  if (!campaign) {
    return <div className="p-8 text-white">Campaign not found.</div>;
  }

  return (
    <div className="p-8 space-y-8 max-w-6xl mx-auto">
      <div>
        <Link href="/" className="inline-flex items-center text-sm text-neutral-400 hover:text-white mb-4">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Dashboard
        </Link>
        <div className="flex items-center gap-4">
          <h1 className="text-3xl font-bold tracking-tight text-white">{campaign.title}</h1>
          <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
            campaign.status === 'completed' || campaign.status === 'published' 
              ? 'bg-blue-600 text-white' 
              : campaign.status === 'failed' 
                ? 'bg-red-600 text-white' 
                : campaign.status === 'pending_approval'
                  ? 'bg-amber-600 text-white'
                  : 'bg-neutral-700 text-white'
          }`}>
            {campaign.status.toUpperCase()}
          </span>
        </div>
        <p className="text-neutral-400 mt-2">Created on {new Date(campaign.created_at).toLocaleString()}</p>
      </div>

      {campaign.status === "pending_approval" && (
        <Card className="bg-neutral-900 border-blue-900/50 text-white p-6 rounded-lg shadow-md border space-y-4">
          <div>
            <h3 className="text-lg font-semibold text-blue-400">Campaign Pending Approval</h3>
            <p className="text-sm text-neutral-400 mt-1">Review the generated captions and images below. Approve to publish immediately, or reject with feedback for revision.</p>
          </div>
          
          {!showRejectForm ? (
            <div className="flex gap-4">
              <Button 
                onClick={() => handleApproval(true)} 
                disabled={submitting}
                className="bg-blue-600 hover:bg-blue-700 text-white font-medium px-6"
              >
                Approve & Post
              </Button>
              <Button 
                onClick={() => setShowRejectForm(true)} 
                disabled={submitting}
                variant="outline"
                className="border-neutral-700 bg-transparent text-white hover:bg-neutral-800"
              >
                Request Revisions (Reject)
              </Button>
            </div>
          ) : (
            <div className="space-y-3 max-w-xl">
              <Label htmlFor="feedback-input" className="text-sm text-neutral-300 font-medium">Revision Instructions / Feedback</Label>
              <textarea
                id="feedback-input"
                placeholder="Describe what needs to be changed (e.g., make it more funny, change the hashtags)..."
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                className="w-full min-h-[100px] bg-neutral-950 border border-neutral-800 rounded-md p-3 text-sm text-white focus:outline-none focus:border-blue-600"
              />
              <div className="flex gap-3">
                <Button 
                  onClick={() => handleApproval(false)} 
                  disabled={submitting || !feedback.trim()}
                  className="bg-red-600 hover:bg-red-700 text-white"
                >
                  Send for Revision
                </Button>
                <Button 
                  onClick={() => setShowRejectForm(false)} 
                  disabled={submitting}
                  variant="ghost"
                  className="text-neutral-400 hover:text-white"
                >
                  Cancel
                </Button>
              </div>
            </div>
          )}
        </Card>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Images Section */}
        <div className="space-y-4">
          <h2 className="text-xl font-semibold text-white">Generated Images</h2>
          {campaign.images && campaign.images.length > 0 ? (
            campaign.images.map((img: any) => (
              <Card key={img.id} className="bg-neutral-900 border-neutral-800 text-white overflow-hidden">
                <div className="aspect-square relative w-full border-b border-neutral-800">
                  <img 
                    src={img.url} 
                    alt="Generated Campaign Graphic" 
                    className="w-full h-full object-cover"
                  />
                  {img.is_selected && (
                    <span className="absolute top-3 right-3 bg-blue-600 text-white px-2.5 py-0.5 rounded-full text-xs font-semibold shadow-sm">
                      Selected for Publishing
                    </span>
                  )}
                </div>
                <CardContent className="p-4">
                  <p className="text-xs text-neutral-400 font-medium mb-1">AI Prompt Used:</p>
                  <p className="text-sm text-neutral-200">{img.prompt}</p>
                </CardContent>
              </Card>
            ))
          ) : (
            <div className="text-neutral-500 italic p-4 border border-dashed border-neutral-800 rounded-lg">
              No images generated for this campaign yet.
            </div>
          )}
        </div>

        {/* Captions Section */}
        <div className="space-y-4">
          <h2 className="text-xl font-semibold text-white">Generated Captions</h2>
          {campaign.posts && campaign.posts.length > 0 ? (
            campaign.posts.map((post: any) => (
              <Card key={post.id} className="bg-neutral-900 border-neutral-800 text-white">
                <CardHeader className="pb-3">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-md capitalize">{post.platform} Post</CardTitle>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold border border-neutral-700 text-neutral-400">
                      {post.status}
                    </span>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="whitespace-pre-wrap text-sm text-neutral-300 bg-neutral-950 p-4 rounded-md border border-neutral-800">
                    {post.content}
                  </div>
                </CardContent>
              </Card>
            ))
          ) : (
            <div className="text-neutral-500 italic p-4 border border-dashed border-neutral-800 rounded-lg">
              No captions generated for this campaign yet.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
