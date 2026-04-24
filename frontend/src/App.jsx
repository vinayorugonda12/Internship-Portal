import React, { useContext } from 'react';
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
