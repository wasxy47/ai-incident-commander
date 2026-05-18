import { notFound } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { IncidentHeader } from "@/components/IncidentHeader";
import { IncidentDashboard } from "@/components/IncidentDashboard";
import { API_URL } from "@/lib/constants";

type Props = {
  params: Promise<{ id: string }>;
};

async function getIncident(id: string) {
  try {
    const res = await fetch(`${API_URL}/api/v1/incidents/${id}`, {
      cache: "no-store",
    });
    if (!res.ok) return null;
    return res.json();
  } catch (error) {
    console.error("Failed to fetch incident", error);
    return null;
  }
}

export default async function IncidentPage({ params }: Props) {
  const resolvedParams = await params;
  const incidentId = resolvedParams.id;

  const incident = await getIncident(incidentId);

  if (!incident) {
    notFound();
  }

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-6">
      <Link 
        href="/" 
        className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors w-fit"
      >
        <ArrowLeft size={16} />
        Back to Mission Control
      </Link>

      <IncidentHeader incident={incident} />
      <IncidentDashboard incidentId={incidentId} />
    </div>
  );
}
