package handler

import (
    "net/http"
    "strconv"

    "github.com/gin-gonic/gin"

    "movie-rating-backend/internal/domain"
    "movie-rating-backend/internal/usecase"
)

type ProjectHandler struct {
    projectUsecase usecase.ProjectUsecase
}

func NewProjectHandler(projectUsecase usecase.ProjectUsecase) *ProjectHandler {
    return &ProjectHandler{projectUsecase: projectUsecase}
}

func (h *ProjectHandler) CreateProject(c *gin.Context) {
    userID, exists := c.Get("userID")
    if !exists {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
        return
    }

    var req domain.CreateProjectRequest
    if err := c.ShouldBindJSON(&req); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    project, err := h.projectUsecase.Create(userID.(uint), req.Name)
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }

    c.JSON(http.StatusCreated, gin.H{
        "id":         project.ID,
        "name":       project.Name,
        "created_at": project.CreatedAt,
        "updated_at": project.UpdatedAt,
    })
}

func (h *ProjectHandler) GetProjects(c *gin.Context) {
    userID, exists := c.Get("userID")
    if !exists {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
        return
    }

    projects, err := h.projectUsecase.GetUserProjects(userID.(uint))
    if err != nil {
        c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
        return
    }

    c.JSON(http.StatusOK, projects)
}

func (h *ProjectHandler) DeleteProject(c *gin.Context) {
    userID, exists := c.Get("userID")
    if !exists {
        c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
        return
    }

    projectIDStr := c.Param("id")
    projectID, err := strconv.ParseUint(projectIDStr, 10, 32)
    if err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": "invalid project id"})
        return
    }

    if err := h.projectUsecase.DeleteProject(uint(projectID), userID.(uint)); err != nil {
        c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
        return
    }

    c.JSON(http.StatusOK, gin.H{"message": "project deleted successfully"})
}