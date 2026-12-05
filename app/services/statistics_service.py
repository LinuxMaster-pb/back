"""Statistics service — business logic for statistics queries.

Services own transaction boundaries and coordinate repositories.
"""

from app.repositories.statistics_repository import StatisticsRepository


class StatisticsService:
    @staticmethod
    def get_dashboard_stats(db) -> dict:
        return StatisticsRepository.get_dashboard_stats(db)

    @staticmethod
    def get_category_distribution(db) -> list[dict]:
        return StatisticsRepository.get_category_distribution(db)

    @staticmethod
    def get_user_stats(db, user_id: int) -> dict:
        return StatisticsRepository.get_user_stats(db, user_id)
