import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/axios';
import { PlusCircle, Trash2, Edit, ExternalLink } from 'lucide-react';

const AdminDashboard = () => {
    const [courses, setCourses] = useState([]);
    const [enrollments, setEnrollments] = useState([]);
    const [newCourse, setNewCourse] = useState({ title: '', description: '', duration: '' });

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        const [c, e] = await Promise.all([
            api.get('/courses'),
            api.get('/admin/enrollments')
        ]);
        setCourses(c.data);
        setEnrollments(e.data);
    };

    const handleCreateCourse = async (e) => {
        e.preventDefault();
        await api.post('/admin/courses', newCourse);
        setNewCourse({ title: '', description: '', duration: '' });
        fetchData();
    };

    const handleDeleteCourse = async (id) => {
        if(window.confirm('Are you sure?')) {
            await api.delete(`/admin/courses/${id}`);
            fetchData();
        }
    };

    return (
        <div className="space-y-8">
            <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-1">
                    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                        <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
                            <PlusCircle className="mr-2 h-5 w-5 text-primary-600" />
                            Create New Course
                        </h2>
                        <form onSubmit={handleCreateCourse} className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700">Course Title</label>
                                <input type="text" required className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500" value={newCourse.title} onChange={e => setNewCourse({...newCourse, title: e.target.value})} />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700">Description</label>
                                <textarea required className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500" value={newCourse.description} onChange={e => setNewCourse({...newCourse, description: e.target.value})} rows="3"></textarea>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700">Duration (e.g. 4 Weeks)</label>
                                <input type="text" required className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500" value={newCourse.duration} onChange={e => setNewCourse({...newCourse, duration: e.target.value})} />
                            </div>
                            <button type="submit" className="w-full bg-primary-600 text-white font-medium py-2 px-4 rounded-md hover:bg-primary-700 transition-colors">Create Course</button>
                        </form>
                    </div>
                </div>

                <div className="lg:col-span-2 space-y-8">
                    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                        <div className="px-6 py-4 border-b border-gray-100 bg-gray-50">
                            <h2 className="text-xl font-bold text-gray-800">Manage Courses</h2>
                        </div>
                        <ul className="divide-y divide-gray-100">
                            {courses.map(course => (
                                <li key={course.id} className="p-6 flex justify-between items-center hover:bg-gray-50 transition-colors">
                                    <div>
                                        <h3 className="font-bold text-gray-900">{course.title}</h3>
                                        <p className="text-sm text-gray-500">{course.duration}</p>
                                    </div>
                                    <div className="flex items-center space-x-3">
                                        <Link to={`/courses/${course.id}`} className="flex items-center text-sm text-primary-600 hover:text-primary-800 bg-primary-50 px-3 py-1.5 rounded-md font-medium transition-colors">
                                            <ExternalLink className="h-4 w-4 mr-1" />
                                            Manage Modules
                                        </Link>
                                        <button onClick={() => handleDeleteCourse(course.id)} className="text-red-500 hover:text-red-700 p-2"><Trash2 className="h-5 w-5" /></button>
                                    </div>
                                </li>
                            ))}
                            {courses.length === 0 && <li className="p-6 text-gray-500 text-center">No courses found</li>}
                        </ul>
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                        <div className="px-6 py-4 border-b border-gray-100 bg-gray-50">
                            <h2 className="text-xl font-bold text-gray-800">Recent Enrollments</h2>
                        </div>
                        <div className="overflow-x-auto">
                            <table className="min-w-full divide-y divide-gray-200">
                                <thead className="bg-gray-50">
                                    <tr>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Course</th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Progress</th>
                                    </tr>
                                </thead>
                                <tbody className="bg-white divide-y divide-gray-200">
                                    {enrollments.map(en => (
                                        <tr key={en.id}>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{en.user.name}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{en.course.title}</td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                                <div className="flex items-center">
                                                    <span className="mr-2">{en.progress}%</span>
                                                    <div className="w-24 bg-gray-200 rounded-full h-1.5">
                                                        <div className="bg-primary-600 h-1.5 rounded-full" style={{ width: `${en.progress}%` }}></div>
                                                    </div>
                                                </div>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            {enrollments.length === 0 && <div className="p-6 text-gray-500 text-center border-t border-gray-100">No enrollments yet</div>}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AdminDashboard;
