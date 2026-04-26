package main

import (
	"log"
	"os"

	"github.com/joho/godotenv"

	"movie-rating-backend/internal/delivery/http"
	"movie-rating-backend/internal/delivery/http/handler"
	"movie-rating-backend/internal/delivery/http/middleware"
	"movie-rating-backend/internal/domain"
	"movie-rating-backend/pkg/db"
	"movie-rating-backend/pkg/hash"
	"movie-rating-backend/pkg/jwt"
	"movie-rating-backend/internal/repository"
	"movie-rating-backend/internal/usecase"
	"movie-rating-backend/pkg/mlclient"
)

func main() {
    if err := godotenv.Load(); err != nil {
        log.Println("No .env file found")
    }

    // Подключение к БД
    database, err := db.NewPostgresDB()
    if err != nil {
        log.Fatal("Failed to connect to database:", err)
    }

    // Автоматическая миграция для новых моделей
    if err := database.AutoMigrate(&domain.PredictionLog{}); err != nil {
        log.Fatal("Failed to migrate prediction_log table:", err)
    }

    // Инициализация сервисов
    jwtService := jwt.NewJWTService(os.Getenv("JWT_SECRET"))
    hashService := hash.NewBcryptHash()
    mlClient := mlclient.NewMLClient(getMLServiceURL())

    userRepo := repository.NewUserRepository(database)
    projectRepo := repository.NewProjectRepository(database)
    predictionRepo := repository.NewPredictionRepository(database)

    authUsecase := usecase.NewAuthUsecase(userRepo, hashService, jwtService)
    projectUsecase := usecase.NewProjectUsecase(projectRepo)
    predictionUsecase := usecase.NewPredictionUsecase(predictionRepo, projectRepo, mlClient)

    authHandler := handler.NewAuthHandler(authUsecase)
    projectHandler := handler.NewProjectHandler(projectUsecase)
    predictionHandler := handler.NewPredictionHandler(predictionUsecase)

    authMiddleware := middleware.NewAuthMiddleware(jwtService)

    router := http.SetupRouter(authHandler, projectHandler, predictionHandler, authMiddleware)

    port := os.Getenv("PORT")
    if port == "" {
        port = "8080"
    }

    log.Printf("Server starting on port %s", port)
    if err := router.Run(":" + port); err != nil {
        log.Fatal("Failed to start server:", err)
    }
}

func getMLServiceURL() string {
    url := os.Getenv("ML_SERVICE_URL")
    if url == "" {
        return "http://localhost:8000"
    }
    return url
}