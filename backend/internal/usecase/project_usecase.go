package usecase

import (
    "errors"

    "movie-rating-backend/internal/domain"
    "movie-rating-backend/internal/repository"
)

type ProjectUsecase interface {
    Create(userID uint, name string) (*domain.Project, error)
    GetUserProjects(userID uint) ([]domain.ProjectResponse, error)
    DeleteProject(projectID, userID uint) error
}

type projectUsecase struct {
    projectRepo repository.ProjectRepository
}

func NewProjectUsecase(projectRepo repository.ProjectRepository) ProjectUsecase {
    return &projectUsecase{projectRepo: projectRepo}
}

func (u *projectUsecase) Create(userID uint, name string) (*domain.Project, error) {
    project := &domain.Project{
        Name:   name,
        UserID: userID,
    }
    if err := u.projectRepo.Create(project); err != nil {
        return nil, errors.New("failed to create project")
    }
    return project, nil
}

func (u *projectUsecase) GetUserProjects(userID uint) ([]domain.ProjectResponse, error) {
    projects, err := u.projectRepo.FindByUserID(userID)
    if err != nil {
        return nil, err
    }
    responses := make([]domain.ProjectResponse, len(projects))
    for i, p := range projects {
        responses[i] = domain.ProjectResponse{
            ID:        p.ID,
            Name:      p.Name,
            CreatedAt: p.CreatedAt,
            UpdatedAt: p.UpdatedAt,
        }
    }
    return responses, nil
}

func (u *projectUsecase) DeleteProject(projectID, userID uint) error {
    project, err := u.projectRepo.FindByID(projectID)
    if err != nil {
        return err
    }
    if project == nil {
        return errors.New("project not found")
    }
    if project.UserID != userID {
        return errors.New("access denied")
    }
    return u.projectRepo.Delete(projectID)
}