import Link from "next/link";
import { ShieldAlert, Activity } from "lucide-react";

export function Navbar() {
  return (
    <nav className="sticky top-0 z-50 w-full border-b border-border/50 bg-background/80 backdrop-blur-md">
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        <Link href="/" className="flex items-center gap-2 transition-opacity hover:opacity-80">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/20 text-primary">
            <ShieldAlert size={20} />
          </div>
          <span className="text-lg font-bold tracking-tight">SentinelOps</span>
        </Link>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 rounded-full border border-border/50 bg-muted/50 px-3 py-1 text-xs font-medium text-muted-foreground">
            <Activity size={14} className="text-green-500" />
            <span>Agent Engine Online</span>
          </div>
        </div>
      </div>
    </nav>
  );
}
