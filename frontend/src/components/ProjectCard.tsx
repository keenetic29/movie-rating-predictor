import React from 'react';
import { Link } from 'react-router-dom';
import { Project } from '../types';

interface ProjectCardProps {
  project: Project;
  onDelete: (id: number) => void;
}

const ProjectCard: React.FC<ProjectCardProps> = ({ project, onDelete }) => {
  return (
    <div className="card p-5 hover:scale-[1.02] transition-transform">
      <Link to={`/projects/${project.id}`}>
        <h3 className="text-xl font-semibold text-white mb-2">{project.name}</h3>
      </Link>
      <p className="text-white/50 text-sm">Создан: {new Date(project.created_at).toLocaleDateString()}</p>
      <button
        onClick={() => onDelete(project.id)}
        className="mt-3 text-red-300 hover:text-red-400 text-sm transition"
      >
        Удалить проект
      </button>
    </div>
  );
};

export default ProjectCard;