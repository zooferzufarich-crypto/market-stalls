import { useState } from "react";
import { useBackendStore } from "@/store/useBackendStore";
import type { ReportJob } from "@/types/api";

export function ReportPanel() {
  const reportJobs = useBackendStore((state) => state.reportJobs);
  const runReportJob = useBackendStore((state) => state.runReportJob);
  const [pendingJobId, setPendingJobId] = useState<string | null>(null);

  const handleRun = async (job: ReportJob) => {
    setPendingJobId(job.id);
    const taskId = await runReportJob(job.id);
    setPendingJobId(null);
    if (taskId) {
      alert(`Отчёт запланирован. Номер задачи: ${taskId}`);
    }
  };

  return (
    <div className="tile">
      <h2>Отчёты</h2>
      <div className="list">
        {reportJobs.map((job) => (
          <div className="list-item" key={job.id}>
            <div>
              <strong>{job.name}</strong>
              <div className="muted">
                {job.channel.toUpperCase()} → {job.destination}
              </div>
              <div className="muted">CRON: {job.cron_expr}</div>
            </div>
            <button
              className="btn"
              onClick={() => handleRun(job)}
              disabled={!job.enabled || pendingJobId === job.id}
            >
              {pendingJobId === job.id ? "..." : "Запустить"}
            </button>
          </div>
        ))}
        {reportJobs.length === 0 && <p className="muted">Отчёты не настроены</p>}
      </div>
    </div>
  );
}
