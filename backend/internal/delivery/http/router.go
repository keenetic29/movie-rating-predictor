package http

import (
    "github.com/gin-gonic/gin"

    "movie-rating-backend/internal/delivery/http/handler"
    "movie-rating-backend/internal/delivery/http/middleware"
)

func SetupRouter(
    authHandler *handler.AuthHandler,
    projectHandler *handler.ProjectHandler,
    predictionHandler *handler.PredictionHandler,
    authMiddleware *middleware.AuthMiddleware,
) *gin.Engine {
    r := gin.Default()

    // Публичные маршруты
    auth := r.Group("/api/auth")
    {
        auth.POST("/register", authHandler.Register)
        auth.POST("/login", authHandler.Login)
    }

    // Защищенные маршруты
    protected := r.Group("/api")
    protected.Use(authMiddleware.Authenticate())
    {
        protected.GET("/me", authHandler.Me)

        projects := protected.Group("/projects")
        {
            projects.POST("/", projectHandler.CreateProject)
            projects.GET("/", projectHandler.GetProjects)
            projects.DELETE("/:id", projectHandler.DeleteProject)

            // Predictions under specific project
            projects.POST("/:id/predictions", predictionHandler.CreatePrediction)
            projects.GET("/:id/predictions", predictionHandler.GetProjectPredictions)
        }
    }

    return r
}