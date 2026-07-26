"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, PlusCircle, Settings, Calendar, History, Image as ImageIcon } from "lucide-react";

export function Sidebar() {
  const pathname = usePathname();

  const links = [
    { href: "/", label: "Dashboard", icon: LayoutDashboard },
    { href: "/campaign/new", label: "New Campaign", icon: PlusCircle },
    { href: "/calendar", label: "Content Calendar", icon: Calendar },
    { href: "/images", label: "Image Library", icon: ImageIcon },
    { href: "/drafts", label: "Drafts & History", icon: History },
    { href: "/settings", label: "Brand Settings", icon: Settings },
  ];

  return (
    <div className="w-64 min-h-screen bg-neutral-900 text-white flex flex-col p-4 border-r border-neutral-800">
      <div className="text-xl font-bold mb-8 px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 bg-clip-text text-transparent">
        Social AI
      </div>
      <nav className="flex-1 space-y-2">
        {links.map((link) => {
          const Icon = link.icon;
          const isActive = pathname === link.href;
          return (
            <Link
              key={link.href}
              href={link.href}
              className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
                isActive ? "bg-neutral-800 text-white" : "text-neutral-400 hover:text-white hover:bg-neutral-800/50"
              }`}
            >
              <Icon className="w-5 h-5" />
              <span>{link.label}</span>
            </Link>
          );
        })}
      </nav>
      <div className="text-sm text-neutral-500 text-center py-4">
        AI Agent v1.0
      </div>
    </div>
  );
}
