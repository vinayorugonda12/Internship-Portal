import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import api from '../api/axios';
import { CheckCircle, PlayCircle, PlusCircle } from 'lucide-react';

const CourseDetails = () => {
    const { courseId } = useParams();
    const [course, setCourse] = useState(null);
    const [modules, setModules] = useState([]);
    const [enrollment, setEnrollment] = useState(null);
    const [loading, setLoading] = useState(true);
    const [isAdmin, setIsAdmin] = useState(false);
    
    // For Admin to add module
    const [newModule, setNewModule] = useState({ title: '', content: '' });

    useEffect(() => {
        const user = JSON.parse(localStorage.getItem('user'));
        if (user?.role === 'ROLE_ADMIN') {
            setIsAdmin(true);
        }
        fetchCourseData();
    }, [courseId]);

    const fetchCourseData = async () => {
        try {
            const [courseRes, modulesRes] = await Promise.all([
                api.get(`/courses/${courseId}`),
                api.get(`/courses/${courseId}/modules`)
            ]);
            setCourse(courseRes.data);
            setModules(modulesRes.data);

            if (!isAdmin) {
                try {
                    const progRes = await api.get(`/progress/course/${courseId}`);
                    setEnrollment(progRes.data);
                } catch(e) {
                    console.log('No enrollment found or error', e);
                }
            }
            setLoading(false);
        } catch (error) {
            console.error("Error fetching course", error);
            setLoading(false);
        }
    };

    const markAsComplete = async (moduleId) => {
        try {
            await api.post(`/progress/module/${moduleId}/complete`);
            fetchCourseData();
        } catch (error) {
            console.error(error);
        }
    };

    const handleAddModule = async (e) => {
        e.preventDefault();
        try {
            await api.post(`/admin/courses/${courseId}/modules`, newModule);
            setNewModule({ title: '', content: '' });
            fetchCourseData();
        } catch (error) {
            alert('Failed to add module');
        }
    };

    if (loading) return <div className="text-center py-12">Loading...</div>;
    if (!course) return <div className="text-center py-12 text-gray-500">Course not found.</div>;

    const completedIds = enrollment?.completedModuleIds || [];

    return (
        <div className="space-y-8 max-w-4xl mx-auto">
            <div className="bg-gradient-to-r from-primary-600 to-primary-800 rounded-2xl shadow-lg p-8 text-white">
                <h1 className="text-3xl font-extrabold mb-2">{course.title}</h1>
                <p className="text-primary-100 text-lg mb-6">{course.description}</p>
                <div className="flex items-center bg-white/20 inline-block px-4 py-2 rounded-full text-sm font-medium">
                    Duration: {course.duration}
                </div>
            </div>

            {isAdmin && (
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 mb-8">
                    <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
                        <PlusCircle className="h-5 w-5 mr-2 text-primary-600" />
                        Add New Module
                    </h3>
                    <form onSubmit={handleAddModule} className="space-y-4">
                        <div>
                            <input type="text" placeholder="Module Title" required className="w-full px-3 py-2 border rounded-md" value={newModule.title} onChange={e => setNewModule({...newModule, title: e.target.value})} />
                        </div>
                        <div>
                            <textarea placeholder="Module Content / Video Link" required className="w-full px-3 py-2 border rounded-md" rows="3" value={newModule.content} onChange={e => setNewModule({...newModule, content: e.target.value})}></textarea>
                        </div>
                        <button type="submit" className="bg-primary-600 text-white px-4 py-2 rounded-md hover:bg-primary-700 font-medium">Add Module</button>
                    </form>
                </div>
            )}

            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="px-6 py-4 border-b border-gray-100 bg-gray-50 flex justify-between items-center">
                    <h2 className="text-xl font-bold text-gray-800">Course Modules</h2>
                    {enrollment && (
                        <div className="text-sm font-medium text-primary-600 bg-primary-50 px-3 py-1 rounded-full">
                            Progress: {enrollment.progress}%
                        </div>
                    )}
                </div>
                
                <div className="divide-y divide-gray-100">
                    {modules.map((module, index) => {
                        const isCompleted = completedIds.includes(module.id);
                        return (
                            <div key={module.id} className={`p-6 transition-colors ${isCompleted ? 'bg-gray-50' : ''}`}>
                                <div className="flex items-start justify-between">
                                    <div className="flex items-start flex-1">
                                        <div className="mt-1 mr-4">
                                            {isCompleted ? (
                                                <CheckCircle className="h-6 w-6 text-green-500" />
                                            ) : (
                                                <PlayCircle className="h-6 w-6 text-gray-400" />
                                            )}
                                        </div>
                                        <div>
                                            <h3 className={`text-lg font-bold ${isCompleted ? 'text-gray-500 line-through' : 'text-gray-900'}`}>
                                                {index + 1}. {module.title}
                                            </h3>
                                            <p className="mt-2 text-gray-600">{module.content}</p>
                                        </div>
                                    </div>
                                    
                                    {!isAdmin && !isCompleted && (
                                        <button 
                                            onClick={() => markAsComplete(module.id)}
                                            className="ml-4 flex-shrink-0 bg-white border border-gray-300 text-gray-700 hover:bg-gray-50 px-4 py-2 rounded-md text-sm font-medium transition-colors"
                                        >
                                            Mark Complete
                                        </button>
                                    )}
                                    {!isAdmin && isCompleted && (
                                        <span className="ml-4 flex-shrink-0 text-green-600 font-medium text-sm flex items-center">
                                            <CheckCircle className="h-4 w-4 mr-1" /> Completed
                                        </span>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                    {modules.length === 0 && (
                        <div className="p-8 text-center text-gray-500">
                            No modules added to this course yet.
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default CourseDetails;
