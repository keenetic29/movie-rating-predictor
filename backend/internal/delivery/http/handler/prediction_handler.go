package handler

import (
    "net/http"
    "strconv"

    "github.com/gin-gonic/gin"

    "movie-rating-backend/internal/domain"
    "movie-rating-backend/internal/usecase"
)

type PredictionHandler struct {
    predictionUsecase usecase.PredictionUsecase
}

func NewPredictionHandler(predictionUsecase usecase.PredictionUsecase) *PredictionHandler {
    return &PredictionHandler{predictionUsecase: predictionUsecase}
}

// CreatePrediction handles POST /api/projects/:id/predictions
func (h *PredictionHandler) CreatePrediction(c *gin.Context) {
    userID, exists := c.Get("userID")
    if !exists {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
        return
    }

    projectIDParam := c.Param("id")
    projectID, err := strconv.ParseUint(projectIDParam, 10, 32)
    if err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "invalid project id"})
        return
    }

    var movie domain.MovieData
    if err := c.ShouldBindJSON(&movie); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    rating, err := h.predictionUsecase.CreatePrediction(userID.(uint), uint(projectID), &movie)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }

    c.JSON(http.StatusOK, gin.H{"rating": rating})
}

// GetProjectPredictions handles GET /api/projects/:id/predictions
func (h *PredictionHandler) GetProjectPredictions(c *gin.Context) {
    userID, exists := c.Get("userID")
    if !exists {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
        return
    }

    projectIDParam := c.Param("id")
    projectID, err := strconv.ParseUint(projectIDParam, 10, 32)
    if err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "invalid project id"})
        return
    }

    predictions, err := h.predictionUsecase.GetProjectPredictions(userID.(uint), uint(projectID))
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }

    c.JSON(http.StatusOK, predictions)
}