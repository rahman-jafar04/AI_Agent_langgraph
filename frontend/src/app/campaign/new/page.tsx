"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Loader2 } from "lucide-react";
import axios from "axios";

export default function NewCampaign() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    title: "",
    user_prompt: "",
    brand_voice: "Professional",
    platforms: ["x"] as string[]
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (formData.platforms.length === 0) {
      alert("Please select at least one target platform.");
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post("http://127.0.0.1:8000/api/v1/campaigns/", {
        title: formData.title,
        user_prompt: formData.user_prompt,
        platforms: formData.platforms,
        brand_voice: formData.brand_voice
      });
      
      // Navigate to a pending approval or list page
      router.push("/");
    } catch (error) {
      console.error("Error creating campaign:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-white">New Campaign</h1>
        <p className="text-neutral-400 mt-2">Generate a full social media campaign with AI</p>
      </div>
      
      <Card className="bg-neutral-900 border-neutral-800 text-white">
        <form onSubmit={handleSubmit}>
          <CardHeader>
            <CardTitle>Campaign Details</CardTitle>
            <CardDescription className="text-neutral-400">Provide a prompt and the AI will handle the rest.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="title">Campaign Title</Label>
              <Input 
                id="title" 
                placeholder="e.g. Summer Sale 2026" 
                className="bg-neutral-950 border-neutral-800"
                value={formData.title}
                onChange={(e) => setFormData({...formData, title: e.target.value})}
                required
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="prompt">Campaign Prompt</Label>
              <Textarea 
                id="prompt" 
                placeholder="Describe what you want to promote, target audience, and key benefits..." 
                className="min-h-[150px] bg-neutral-950 border-neutral-800"
                value={formData.user_prompt}
                onChange={(e) => setFormData({...formData, user_prompt: e.target.value})}
                required
              />
            </div>

            <div className="space-y-3">
              <Label>Target Platforms</Label>
              <div className="flex flex-wrap gap-4">
                {[
                  { id: "x", label: "X (Twitter)" },
                  { id: "facebook", label: "Facebook" },
                  { id: "instagram", label: "Instagram" },
                  { id: "linkedin", label: "LinkedIn" }
                ].map((platform) => (
                  <label key={platform.id} className="flex items-center space-x-2 text-sm text-white cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={formData.platforms.includes(platform.id)}
                      onChange={(e) => {
                        const updated = e.target.checked
                          ? [...formData.platforms, platform.id]
                          : formData.platforms.filter((p) => p !== platform.id);
                        setFormData({ ...formData, platforms: updated });
                      }}
                      className="rounded border-neutral-800 bg-neutral-950 text-blue-600 focus:ring-0 focus:ring-offset-0 h-4 w-4 accent-blue-600 cursor-pointer"
                    />
                    <span>{platform.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="voice">Brand Voice</Label>
              <Select value={formData.brand_voice} onValueChange={(v) => setFormData({...formData, brand_voice: v || "Professional"})}>
                <SelectTrigger className="bg-neutral-950 border-neutral-800">
                  <SelectValue placeholder="Select a brand voice" />
                </SelectTrigger>
                <SelectContent className="bg-neutral-900 border-neutral-800 text-white">
                  <SelectItem value="Professional">Professional</SelectItem>
                  <SelectItem value="Friendly">Friendly</SelectItem>
                  <SelectItem value="Funny">Funny</SelectItem>
                  <SelectItem value="Luxury">Luxury</SelectItem>
                  <SelectItem value="Educational">Educational</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </CardContent>
          <CardFooter className="flex justify-between border-t border-neutral-800 pt-6">
            <Button variant="outline" type="button" onClick={() => router.back()} className="border-neutral-700 bg-transparent hover:bg-neutral-800 text-white">
              Cancel
            </Button>
            <Button type="submit" disabled={loading} className="bg-blue-600 hover:bg-blue-700 text-white">
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              Generate Campaign
            </Button>
          </CardFooter>
        </form>
      </Card>
    </div>
  );
}
