import React, { useEffect, useState } from 'react';
import { getProjects, createProject, deleteProject } from '../api/client';
import { Project } from '../types';
import ProjectCard from '../components/ProjectCard';

const Dashboard: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [newProjectName, setNewProjectName] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchProjects = async () => {
    try {
      const res = await getProjects();
      setProjects(res.data);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Не удалось загрузить проекты');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProjects();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newProjectName.trim()) return;
    try {
      await createProject(newProjectName);
      setNewProjectName('');
      fetchProjects();
    } catch (err: any) {
      alert(err.response?.data?.error || 'Ошибка создания');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Удалить проект и все прогнозы?')) return;
    try {
      await deleteProject(id);
      fetchProjects();
    } catch (err: any) {
      alert(err.response?.data?.error || 'Ошибка удаления');
    }
  };

  if (loading) return <div className="text-white text-center">Загрузка проектов...</div>;

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">Мои проекты</h1>
        <p className="text-white/60">Создайте проект для анализа фильмов</p>
      </div>

      <form onSubmit={handleCreate} className="card p-6 mb-8 flex flex-col sm:flex-row gap-4">
        <input
          type="text"
          value={newProjectName}
          onChange={(e) => setNewProjectName(e.target.value)}
          placeholder="Название нового проекта"
          className="flex-1 bg-white/10 border border-white/20 rounded-lg p-2 text-white"
          required
        />
        <button type="submit" className="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition">
          + Создать проект
        </button>
      </form>

      {error && <div className="bg-red-500/20 text-red-200 p-3 rounded mb-4">{error}</div>}

      {projects.length === 0 ? (
        <div className="card p-12 text-center">
          <p className="text-white/60">У вас пока нет проектов. Создайте первый выше.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map(proj => (
            <ProjectCard key={proj.id} project={proj} onDelete={handleDelete} />
          ))}
        </div>
      )}
    </div>
  );
};

export default Dashboard;