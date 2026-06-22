from locust import HttpUser, task, between

class MusicRecommenderUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def get_tracks(self):
        self.client.get("/api/tracks/")

    @task(1)
    def get_recommendations(self):
        self.client.get("/api/recommendations/user/1?limit=10")

    @task(1)
    def health_check(self):
        self.client.get("/health")