import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/axios';
import { BookOpen, Award, Clock } from 'lucide-react';

const CandidateDashboard = () => {
    const [courses, setCourses] = useState([]);
    const [enrollments, setEnrollments] = useState([]);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [coursesRes, enrollmentsRes] = await Promise.all([
                api.get('/courses'),
                api.get('/enrollments/my')
            ]);
            setCourses(coursesRes.data);
            setEnrollments(enrollmentsRes.data);
        } catch (error) {
            console.error("Error fetching data", error);
        }
    };

    const handleEnroll = async (courseId) => {
        try {
            await api.post(`/enrollments/course/${courseId}`);
            fetchData();
        } catch (error) {
            alert("Error enrolling or already enrolled");
        }
    };

    const enrolledCourseIds = enrollments.map(e => e.course.id);
    const availableCourses = courses.filter(c => !enrolledCourseIds.includes(c.id));

    return (
        <div className="space-y-8">
            <h1 className="text-3xl font-bold text-gray-900">My Dashboard</h1>

            <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4 flex items-center">
                    <BookOpen className="mr-2 h-6 w-6 text-primary-600" />
                    My Enrolled Courses
                </h2>
                {enrollments.length === 0 ? (
                    <p className="text-gray-500 bg-white p-6 rounded-lg border border-gray-100 shadow-sm">You have not enrolled in any courses yet.</p>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {enrollments.map(enrollment => (
                            <div key={enrollment.id} className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
                                <div className="p-6">
                                    <h3 className="text-xl font-bold text-gray-900 mb-2">{enrollment.course.title}</h3>
                                    <p className="text-gray-600 text-sm mb-4 line-clamp-2">{enrollment.course.description}</p>
                                    
                                    <div className="mb-4">
                                        <div className="flex justify-between text-sm mb-1 font-medium">
                                            <span className="text-gray-700">Progress</span>
                                            <span className="text-primary-600">{enrollment.progress}%</span>
                                        </div>
                                        <div className="w-full bg-gray-200 rounded-full h-2.5">
                                            <div className="bg-primary-600 h-2.5 rounded-full transition-all duration-500" style={{ width: `${enrollment.progress}%` }}></div>
                                        </div>
                                    </div>

                                    <div className="flex space-x-2">
                                        <Link 
                                            to={`/courses/${enrollment.course.id}`} 
                                            className="flex-1 bg-primary-50 text-primary-700 text-center py-2 rounded-md font-medium hover:bg-primary-100 transition-colors"
                                        >
                                            Continue Learning
                                        </Link>
                                        {enrollment.progress === 100 && (
                                            <button 
                                                className="flex-1 bg-green-50 text-green-700 text-center py-2 rounded-md font-medium hover:bg-green-100 transition-colors flex items-center justify-center"
                                                onClick={async () => {
                                                    try {
                                                        await api.post(`/certificates/generate/${enrollment.course.id}`);
                                                        alert("Certificate generated! You can download it now.");
                                                    } catch (e) {
                                                        alert(e.response?.data || "Already generated");
                                                    }
                                                    window.open(`http://localhost:8080/api/certificates/download/${enrollment.course.id}`, '_blank');
                                                }}
                                            >
                                                <Award className="h-4 w-4 mr-1" /> Cert
                                            </button>
                                        )}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </section>

            <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4 flex items-center">
                    <Clock className="mr-2 h-6 w-6 text-primary-600" />
                    Available Courses
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {availableCourses.map(course => (
                        <div key={course.id} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex flex-col justify-between hover:shadow-md transition-shadow">
                            <div>
                                <h3 className="text-xl font-bold text-gray-900 mb-2">{course.title}</h3>
                                <p className="text-gray-600 text-sm mb-4 line-clamp-3">{course.description}</p>
                                <div className="text-sm text-gray-500 mb-6 font-medium">
                                    Duration: <span className="text-gray-800">{course.duration}</span>
                                </div>
                            </div>
                            <button
                                onClick={() => handleEnroll(course.id)}
                                className="w-full bg-primary-600 text-white font-medium py-2 px-4 rounded-md hover:bg-primary-700 transition-colors"
                            >
                                Enroll Now
                            </button>
                        </div>
                    ))}
                    {availableCourses.length === 0 && (
                        <p className="text-gray-500 col-span-full">No more courses available right now.</p>
                    )}
                </div>
            </section>
        </div>
    );
};

export default CandidateDashboard;
