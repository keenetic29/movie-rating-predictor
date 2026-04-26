package usecase

import (
    "encoding/json"
    "errors"

    "movie-rating-backend/internal/domain"
    "movie-rating-backend/pkg/mlclient"
    "movie-rating-backend/internal/repository"
)

type PredictionUsecase interface {
    CreatePrediction(userID, projectID uint, movie *domain.MovieData) (float64, error)
    GetProjectPredictions(userID, projectID uint) ([]domain.PredictionLog, error)
}

type predictionUsecase struct {
    predRepo    repository.PredictionRepository
    projectRepo repository.ProjectRepository
    mlClient    mlclient.MLClient
}

func NewPredictionUsecase(
    predRepo repository.PredictionRepository,
    projectRepo repository.ProjectRepository,
    mlClient mlclient.MLClient,
) PredictionUsecase {
    return &predictionUsecase{
        predRepo:    predRepo,
        projectRepo: projectRepo,
        mlClient:    mlClient,
    }
}

func (u *predictionUsecase) CreatePrediction(userID, projectID uint, movie *domain.MovieData) (float64, error) {
    // Проверяем, что проект существует и принадлежит пользователю
    project, err := u.projectRepo.FindByID(projectID)
    if err != nil {
        return 0, err
    }

    if project == nil {
        return 0, errors.New("project not found")
    }
	
    if project.UserID != userID {
        return 0, errors.New("access denied")
    }

    // Call ML service
    rating, err := u.mlClient.Predict(movie)
    if err != nil {
        return 0, err
    }

    // Save prediction log
    inputJSON, err := json.Marshal(movie)
    if err != nil {
        return 0, err
    }

    log := &domain.PredictionLog{
        ProjectID: projectID,
        Rating:    rating,
        InputData: string(inputJSON),
    }

    if err := u.predRepo.Create(log); err != nil {
        return 0, err
    }

    return rating, nil
}

func (u *predictionUsecase) GetProjectPredictions(projectID, userID uint) ([]domain.PredictionLog, error) {
    // Verify project belongs to user
    project, err := u.projectRepo.FindByID(projectID)
    if err != nil {
        return nil, err
    }
    if project == nil {
        return nil, errors.New("project not found")
    }
    if project.UserID != userID {
        return nil, errors.New("access denied")
    }

    return u.predRepo.GetByProjectID(projectID)
}