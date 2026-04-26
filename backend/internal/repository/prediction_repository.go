package repository

import (
    "gorm.io/gorm"

    "movie-rating-backend/internal/domain"
)

type PredictionRepository interface {
    Create(log *domain.PredictionLog) error
    GetByProjectID(projectID uint) ([]domain.PredictionLog, error)
    GetByID(id uint) (*domain.PredictionLog, error)
}

type predictionRepository struct {
    db *gorm.DB
}

func NewPredictionRepository(db *gorm.DB) PredictionRepository {
    return &predictionRepository{db: db}
}

func (r *predictionRepository) Create(log *domain.PredictionLog) error {
    return r.db.Create(log).Error
}

func (r *predictionRepository) GetByProjectID(projectID uint) ([]domain.PredictionLog, error) {
    var logs []domain.PredictionLog
    err := r.db.Where("project_id = ?", projectID).Order("created_at desc").Find(&logs).Error
    return logs, err
}

func (r *predictionRepository) GetByID(id uint) (*domain.PredictionLog, error) {
    var log domain.PredictionLog
    err := r.db.First(&log, id).Error
    if err != nil {
        return nil, err
    }
    return &log, nil
}