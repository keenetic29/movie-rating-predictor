package repository

import (
    "errors"

    "gorm.io/gorm"

    "movie-rating-backend/internal/domain"
)

type ProjectRepository interface {
    Create(project *domain.Project) error
    FindByID(id uint) (*domain.Project, error)
    FindByUserID(userID uint) ([]domain.Project, error)
    Delete(id uint) error
}

type projectRepository struct {
    db *gorm.DB
}

func NewProjectRepository(db *gorm.DB) ProjectRepository {
    return &projectRepository{db: db}
}

func (r *projectRepository) Create(project *domain.Project) error {
    return r.db.Create(project).Error
}

func (r *projectRepository) FindByID(id uint) (*domain.Project, error) {
    var project domain.Project
    err := r.db.Preload("User").First(&project, id).Error
    if errors.Is(err, gorm.ErrRecordNotFound) {
        return nil, nil
    }
    return &project, err
}

func (r *projectRepository) FindByUserID(userID uint) ([]domain.Project, error) {
    var projects []domain.Project
    err := r.db.Where("user_id = ?", userID).Find(&projects).Error
    return projects, err
}

func (r *projectRepository) Delete(id uint) error {
    return r.db.Delete(&domain.Project{}, id).Error
}