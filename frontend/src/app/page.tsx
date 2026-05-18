import { MissionControl } from "@/components/MissionControl";
import { ProjectExplanation } from "@/components/ProjectExplanation";
import { ArchitectureChart } from "@/components/ArchitectureChart";

export default function Home() {
  return (
    <div className="flex flex-col gap-4">
      <ProjectExplanation />
      <MissionControl />
      <ArchitectureChart />
    </div>
  );
}
