from collections import Counter


class ReportService:
    def __init__(self, repository):
        self.repository = repository

    async def get_summary(self):
        tasks = await self.repository.get_all()
        by_status = Counter(map(lambda task: task.status, tasks))
        closed = filter(lambda task: task.closed_at is not None, tasks)
        hours = [(task.closed_at - task.created_at).total_seconds() / 3600 for task in closed]
        average = round(sum(hours) / len(hours), 2) if hours else None
        return {
            "total": len(tasks),
            "open_tasks": by_status["open"],
            "by_status": by_status,
            "average_close_hours": average,
        }