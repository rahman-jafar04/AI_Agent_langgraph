"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Activity, FileText, CheckCircle, Image as ImageIcon } from "lucide-react";
import axios from "axios";
import Link from "next/link";

export default function Dashboard() {
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCampaigns = async () => {
      try {
        const response = await axios.get("http://127.0.0.1:8000/api/v1/campaigns/");
        setCampaigns(response.data);
      } catch (error) {
        console.error("Failed to fetch campaigns:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchCampaigns();
  }, []);

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-white">Dashboard</h1>
        <p className="text-neutral-400 mt-2">Overview of your AI Social Media Campaigns</p>
      </div>
      
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="bg-neutral-900 border-neutral-800 text-white">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Total Campaigns</CardTitle>
            <Activity className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{campaigns.length}</div>
            <p className="text-xs text-neutral-500">Created so far</p>
          </CardContent>
        </Card>
      </div>
      
      <div className="grid gap-4 md:grid-cols-2">
        <Card className="bg-neutral-900 border-neutral-800 text-white">
          <CardHeader>
            <CardTitle>Recent Campaigns</CardTitle>
            <CardDescription className="text-neutral-400">Your most recently created campaigns.</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="text-neutral-400">Loading campaigns...</div>
            ) : campaigns.length === 0 ? (
              <div className="text-neutral-400">No campaigns found. Create one!</div>
            ) : (
              <div className="space-y-4">
                {campaigns.slice(0, 5).map((campaign) => (
                  <div key={campaign.id} className="flex items-center justify-between border-b border-neutral-800 pb-4">
                    <div>
                      <p className="text-sm font-medium leading-none">{campaign.title}</p>
                      <p className="text-sm text-neutral-500 mt-1">Status: <span className="uppercase">{campaign.status}</span></p>
                    </div>
                    <div className="flex flex-col items-end gap-1">
                      <Link href={`/campaign/${campaign.id}`}>
                        <span className="text-sm text-blue-500 hover:underline cursor-pointer">View Details</span>
                      </Link>
                      <span className="text-xs text-neutral-400">
                        {new Date(campaign.created_at).toLocaleString()}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
