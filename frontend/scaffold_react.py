import os

base_dir = r"c:\Users\varsh\OneDrive\Desktop\internship portal\frontend\src"

directories = ["api", "context", "components", "pages"]
for d in directories:
    os.makedirs(os.path.join(base_dir, d), exist_ok=True)

files = {
    "api/axios.js": """import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8080/api',
});

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
}, (error) => Promise.reject(error));

export default api;
""",
    "context/AuthContext.jsx": """import React, { createContext, useState, useEffect } from 'react';
import { jwtDecode } from 'jwt-decode';
import api from '../api/axios';

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                const decoded = jwtDecode(token);
                // We'll also fetch user details from local storage for simplicity
                const storedUser = JSON.parse(localStorage.getItem('user'));
                setUser(storedUser);
            } catch (error) {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
            }
        }
        setLoading(false);
    }, []);

    const login = async (email, password) => {
        const res = await api.post('/auth/login', { email, password });
        localStorage.setItem('token', res.data.token);
        const userData = {
            id: res.data.id,
            name: res.data.name,
            email: res.data.email,
            role: res.data.role
        };
        localStorage.setItem('user', JSON.stringify(userData));
        setUser(userData);
    };

    const logout = () => {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, login, logout, loading }}>
            {children}
        </AuthContext.Provider>
    );
};
""",
    "components/ProtectedRoute.jsx": """import React, { useContext } from 'react';
import { Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const ProtectedRoute = ({ children, roleRequired }) => {
    const { user, loading } = useContext(AuthContext);

    if (loading) return <div>Loading...</div>;

    if (!user) return <Navigate to="/login" replace />;

    if (roleRequired && user.role !== roleRequired) {
        return <Navigate to="/" replace />;
    }

    return children;
};

export default ProtectedRoute;
""",
    "components/Navbar.jsx": """import React, { useContext } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { LogOut, User, BookOpen } from 'lucide-react';

const Navbar = () => {
    const { user, logout } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="bg-white shadow-md">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                    <div className="flex items-center">
                        <BookOpen className="h-8 w-8 text-primary-600 mr-2" />
                        <Link to="/" className="text-xl font-bold text-gray-900">
                            Internship Portal
                        </Link>
                    </div>
                    <div className="flex items-center space-x-4">
                        {user ? (
                            <>
                                <span className="text-sm font-medium text-gray-700 flex items-center">
                                    <User className="h-5 w-5 mr-1 text-gray-500" />
                                    {user.name} ({user.role === 'ROLE_ADMIN' ? 'Admin' : 'Candidate'})
                                </span>
                                <button
                                    onClick={handleLogout}
                                    className="flex items-center text-sm font-medium text-red-600 hover:text-red-800"
                                >
                                    <LogOut className="h-5 w-5 mr-1" />
                                    Logout
                                </button>
                            </>
                        ) : (
                            <>
                                <Link to="/login" className="text-gray-700 hover:text-primary-600 font-medium">Login</Link>
                                <Link to="/signup" className="bg-primary-600 text-white px-4 py-2 rounded-md hover:bg-primary-700 font-medium">Sign Up</Link>
                            </>
                        )}
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
""",
    "App.jsx": """import React, { useContext } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, AuthContext } from './context/AuthContext';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Signup from './pages/Signup';
import CandidateDashboard from './pages/CandidateDashboard';
import AdminDashboard from './pages/AdminDashboard';
import CourseDetails from './pages/CourseDetails';

const HomeRedirect = () => {
    const { user, loading } = useContext(AuthContext);
    if (loading) return <div>Loading...</div>;
    if (!user) return <Navigate to="/login" />;
    return user.role === 'ROLE_ADMIN' ? <Navigate to="/admin" /> : <Navigate to="/dashboard" />;
};

function App() {
    return (
        <AuthProvider>
            <Router>
                <div className="min-h-screen bg-gray-50">
                    <Navbar />
                    <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
                        <Routes>
                            <Route path="/" element={<HomeRedirect />} />
                            <Route path="/login" element={<Login />} />
                            <Route path="/signup" element={<Signup />} />
                            <Route 
                                path="/dashboard" 
                                element={<ProtectedRoute><CandidateDashboard /></ProtectedRoute>} 
                            />
                            <Route 
                                path="/courses/:courseId" 
                                element={<ProtectedRoute><CourseDetails /></ProtectedRoute>} 
                            />
                            <Route 
                                path="/admin" 
                                element={<ProtectedRoute roleRequired="ROLE_ADMIN"><AdminDashboard /></ProtectedRoute>} 
                            />
                        </Routes>
                    </main>
                </div>
            </Router>
        </AuthProvider>
    );
}

export default App;
""",
    "pages/Login.jsx": """import React, { useState, useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { BookOpen } from 'lucide-react';

const Login = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await login(email, password);
            navigate('/');
        } catch (err) {
            setError(err.response?.data?.message || 'Login failed. Please check your credentials.');
        }
    };

    return (
        <div className="min-h-[80vh] flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 space-y-8 border border-gray-100">
                <div className="text-center">
                    <div className="flex justify-center mb-4">
                        <div className="bg-primary-50 p-3 rounded-full">
                            <BookOpen className="h-10 w-10 text-primary-600" />
                        </div>
                    </div>
                    <h2 className="text-3xl font-extrabold text-gray-900">Welcome Back</h2>
                    <p className="mt-2 text-sm text-gray-600">
                        Sign in to your account
                    </p>
                </div>
                <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
                    {error && (
                        <div className="bg-red-50 text-red-500 p-3 rounded-md text-sm border border-red-200">
                            {error}
                        </div>
                    )}
                    <div className="space-y-4">
                        <div>
                            <label className="text-sm font-medium text-gray-700">Email Address</label>
                            <input
                                type="email"
                                required
                                className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
                                placeholder="Email address"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                            />
                        </div>
                        <div>
                            <label className="text-sm font-medium text-gray-700">Password</label>
                            <input
                                type="password"
                                required
                                className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
                                placeholder="Password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>
                    </div>

                    <div>
                        <button
                            type="submit"
                            className="group relative w-full flex justify-center py-2.5 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 shadow-sm transition-colors duration-200"
                        >
                            Sign In
                        </button>
                    </div>
                </form>
                <div className="text-center text-sm">
                    <span className="text-gray-600">Don't have an account? </span>
                    <Link to="/signup" className="font-medium text-primary-600 hover:text-primary-500">
                        Sign up here
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default Login;
""",
    "pages/Signup.jsx": """import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import api from '../api/axios';
import { BookOpen } from 'lucide-react';

const Signup = () => {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [role, setRole] = useState('candidate'); // Default to candidate
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await api.post('/auth/signup', { name, email, password, role });
            setSuccess('Registration successful! Redirecting to login...');
            setTimeout(() => navigate('/login'), 2000);
        } catch (err) {
            setError(err.response?.data?.message || 'Registration failed.');
        }
    };

    return (
        <div className="min-h-[80vh] flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 space-y-8 border border-gray-100">
                <div className="text-center">
                    <div className="flex justify-center mb-4">
                        <div className="bg-primary-50 p-3 rounded-full">
                            <BookOpen className="h-10 w-10 text-primary-600" />
                        </div>
                    </div>
                    <h2 className="text-3xl font-extrabold text-gray-900">Create Account</h2>
                    <p className="mt-2 text-sm text-gray-600">
                        Join the internship portal today
                    </p>
                </div>
                <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
                    {error && (
                        <div className="bg-red-50 text-red-500 p-3 rounded-md text-sm border border-red-200">
                            {error}
                        </div>
                    )}
                    {success && (
                        <div className="bg-green-50 text-green-600 p-3 rounded-md text-sm border border-green-200">
                            {success}
                        </div>
                    )}
                    <div className="space-y-4">
                        <div>
                            <label className="text-sm font-medium text-gray-700">Full Name</label>
                            <input
                                type="text"
                                required
                                className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
                                placeholder="Full name"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                            />
                        </div>
                        <div>
                            <label className="text-sm font-medium text-gray-700">Email Address</label>
                            <input
                                type="email"
                                required
                                className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
                                placeholder="Email address"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                            />
                        </div>
                        <div>
                            <label className="text-sm font-medium text-gray-700">Password</label>
                            <input
                                type="password"
                                required
                                className="mt-1 appearance-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 focus:z-10 sm:text-sm"
                                placeholder="Password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>
                        <div>
                            <label className="text-sm font-medium text-gray-700">Register as</label>
                            <select
                                className="mt-1 block w-full px-3 py-2 border border-gray-300 bg-white rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm text-gray-900"
                                value={role}
                                onChange={(e) => setRole(e.target.value)}
                            >
                                <option value="candidate">Candidate</option>
                                <option value="admin">Admin</option>
                            </select>
                        </div>
                    </div>

                    <div>
                        <button
                            type="submit"
                            className="group relative w-full flex justify-center py-2.5 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 shadow-sm transition-colors duration-200"
                        >
                            Sign Up
                        </button>
                    </div>
                </form>
                <div className="text-center text-sm">
                    <span className="text-gray-600">Already have an account? </span>
                    <Link to="/login" className="font-medium text-primary-600 hover:text-primary-500">
                        Sign in
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default Signup;
""",
    "pages/CandidateDashboard.jsx": """import React, { useState, useEffect } from 'react';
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
""",
    "pages/AdminDashboard.jsx": """import React, { useState, useEffect } from 'react';
import api from '../api/axios';
import { PlusCircle, Trash2, Edit } from 'lucide-react';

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
                                    <div className="flex space-x-2">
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
""",
    "pages/CourseDetails.jsx": """import React, { useState, useEffect } from 'react';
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
"""
}

for filepath, content in files.items():
    full_path = os.path.join(base_dir, filepath)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print("React frontend files generated successfully.")
