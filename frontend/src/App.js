import React, { useState, useEffect } from 'react';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

function App() {
  const [currentView, setCurrentView] = useState('home');
  const [user, setUser] = useState(null);
  const [robots, setRobots] = useState([]);
  const [selectedRobot, setSelectedRobot] = useState(null);
  const [bookings, setBookings] = useState([]);
  const [serviceProviders, setServiceProviders] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');

  // Authentication forms state
  const [authMode, setAuthMode] = useState('login');
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    full_name: '',
    role: 'buyer',
    company_name: '',
    phone: ''
  });

  useEffect(() => {
    // Check for stored auth token
    const token = localStorage.getItem('auth_token');
    const userData = localStorage.getItem('user_data');
    if (token && userData) {
      setUser(JSON.parse(userData));
    }
    
    fetchRobots();
    fetchServiceProviders();
  }, []);

  useEffect(() => {
    if (user) {
      fetchBookings();
    }
  }, [user]);

  const fetchRobots = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/robots`);
      const data = await response.json();
      setRobots(data);
    } catch (error) {
      console.error('Error fetching robots:', error);
    }
  };

  const fetchServiceProviders = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/service-providers`);
      const data = await response.json();
      setServiceProviders(data);
    } catch (error) {
      console.error('Error fetching service providers:', error);
    }
  };

  const fetchBookings = async () => {
    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch(`${API_BASE_URL}/api/bookings`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const data = await response.json();
      setBookings(data);
    } catch (error) {
      console.error('Error fetching bookings:', error);
    }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    try {
      const endpoint = authMode === 'login' ? '/api/auth/login' : '/api/auth/signup';
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(formData)
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('auth_token', data.access_token);
        localStorage.setItem('user_data', JSON.stringify(data.user));
        setUser(data.user);
        setCurrentView('marketplace');
        
        // Reset form
        setFormData({
          email: '',
          password: '',
          full_name: '',
          role: 'buyer',
          company_name: '',
          phone: ''
        });
      } else {
        const error = await response.json();
        alert(error.detail || 'Authentication failed');
      }
    } catch (error) {
      console.error('Auth error:', error);
      alert('Network error. Please try again.');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_data');
    setUser(null);
    setCurrentView('home');
  };

  const createBooking = async (robotId, serviceType) => {
    if (!user) {
      alert('Please login to book services');
      return;
    }

    const bookingData = {
      robot_id: robotId,
      service_type: serviceType,
      preferred_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      location: 'Zurich, Switzerland',
      requirements: `Request for ${serviceType} service`
    };

    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch(`${API_BASE_URL}/api/bookings`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(bookingData)
      });

      if (response.ok) {
        alert('Booking created successfully!');
        fetchBookings();
      } else {
        alert('Failed to create booking');
      }
    } catch (error) {
      console.error('Booking error:', error);
      alert('Network error. Please try again.');
    }
  };

  const filteredRobots = selectedCategory === 'all' 
    ? robots 
    : robots.filter(robot => robot.category === selectedCategory);

  const categories = [
    { id: 'all', name: 'All Robots', icon: '🤖' },
    { id: 'cleaning', name: 'Cleaning', icon: '🧹' },
    { id: 'service', name: 'Service', icon: '🛎️' },
    { id: 'delivery', name: 'Delivery', icon: '📦' },
    { id: 'industrial', name: 'Industrial', icon: '🏭' },
    { id: 'marketing', name: 'Marketing', icon: '📢' }
  ];

  // Home/Landing Page
  if (currentView === 'home') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        {/* Header */}
        <header className="bg-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-6">
              <div className="flex items-center">
                <img 
                  src="https://www.getdone.ch/web/image/3294-6928ca51/black_bg.png" 
                  alt="GetDone Logo" 
                  className="h-10 w-auto mr-4"
                />
                <h1 className="text-2xl font-bold text-gray-900">Swiss Robotics Platform</h1>
              </div>
              <nav className="flex space-x-8">
                <button 
                  onClick={() => setCurrentView('auth')}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg font-medium transition-colors"
                >
                  Get Started
                </button>
              </nav>
            </div>
          </div>
        </header>

        {/* Hero Section */}
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-5xl font-bold text-gray-900 mb-6">
                  Transform Your Business with
                  <span className="text-blue-600"> Smart Robotics</span>
                </h2>
                <p className="text-xl text-gray-600 mb-8">
                  Switzerland's premier B2B platform for commercial robots. Discover, compare, and deploy 
                  cutting-edge automation solutions from Pudu Robotics and certified service partners.
                </p>
                <div className="flex flex-col sm:flex-row gap-4">
                  <button 
                    onClick={() => setCurrentView('auth')}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 rounded-lg font-medium text-lg transition-colors"
                  >
                    Explore Robots
                  </button>
                  <button 
                    onClick={() => setCurrentView('auth')}
                    className="border-2 border-blue-600 text-blue-600 hover:bg-blue-600 hover:text-white px-8 py-4 rounded-lg font-medium text-lg transition-colors"
                  >
                    Become a Partner
                  </button>
                </div>
              </div>
              <div className="relative">
                <img 
                  src="https://images.unsplash.com/photo-1655393001768-d946c97d6fd1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzd8MHwxfHNlYXJjaHwxfHxpbmR1c3RyaWFsJTIwcm9ib3RzfGVufDB8fHxibHVlfDE3NTQ0MDE5MDV8MA&ixlib=rb-4.1.0&q=85" 
                  alt="Industrial Robot" 
                  className="rounded-2xl shadow-2xl"
                />
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h3 className="text-3xl font-bold text-gray-900 mb-4">Why Choose Our Platform?</h3>
              <p className="text-xl text-gray-600">Complete robotics ecosystem for Swiss businesses</p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              <div className="text-center p-8 bg-blue-50 rounded-xl">
                <div className="text-4xl mb-4">🤖</div>
                <h4 className="text-xl font-bold text-gray-900 mb-4">Premium Robots</h4>
                <p className="text-gray-600">Access to Pudu Robotics' complete range of commercial robots</p>
              </div>
              <div className="text-center p-8 bg-green-50 rounded-xl">
                <div className="text-4xl mb-4">🔧</div>
                <h4 className="text-xl font-bold text-gray-900 mb-4">Expert Services</h4>
                <p className="text-gray-600">Certified installation, maintenance, and support partners</p>
              </div>
              <div className="text-center p-8 bg-purple-50 rounded-xl">
                <div className="text-4xl mb-4">🎯</div>
                <h4 className="text-xl font-bold text-gray-900 mb-4">AI-Powered Matching</h4>
                <p className="text-gray-600">Smart recommendations tailored to your business needs</p>
              </div>
            </div>
          </div>
        </section>

        {/* Industries */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h3 className="text-3xl font-bold text-gray-900 mb-4">Industries We Serve</h3>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              {[
                { name: 'Hospitality', icon: '🏨' },
                { name: 'Healthcare', icon: '🏥' },
                { name: 'Retail', icon: '🛒' },
                { name: 'Manufacturing', icon: '🏭' },
                { name: 'Offices', icon: '🏢' },
                { name: 'Education', icon: '🎓' },
                { name: 'Logistics', icon: '📦' },
                { name: 'Food Service', icon: '🍽️' }
              ].map((industry, index) => (
                <div key={index} className="text-center p-6 bg-white rounded-lg shadow-sm">
                  <div className="text-3xl mb-2">{industry.icon}</div>
                  <p className="font-medium text-gray-900">{industry.name}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    );
  }

  // Authentication Page
  if (currentView === 'auth') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-md w-full space-y-8 bg-white p-8 rounded-xl shadow-lg">
          <div>
            <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
              {authMode === 'login' ? 'Sign in to your account' : 'Create your account'}
            </h2>
          </div>
          <form className="mt-8 space-y-6" onSubmit={handleAuth}>
            {authMode === 'signup' && (
              <>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Full Name</label>
                  <input
                    type="text"
                    required
                    value={formData.full_name}
                    onChange={(e) => setFormData({...formData, full_name: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Role</label>
                  <select
                    value={formData.role}
                    onChange={(e) => setFormData({...formData, role: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="buyer">Buyer (Facility Manager)</option>
                    <option value="service_provider">Service Provider</option>
                    <option value="manufacturer">Manufacturer</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Company Name</label>
                  <input
                    type="text"
                    value={formData.company_name}
                    onChange={(e) => setFormData({...formData, company_name: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>
              </>
            )}
            <div>
              <label className="block text-sm font-medium text-gray-700">Email</label>
              <input
                type="email"
                required
                value={formData.email}
                onChange={(e) => setFormData({...formData, email: e.target.value})}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Password</label>
              <input
                type="password"
                required
                value={formData.password}
                onChange={(e) => setFormData({...formData, password: e.target.value})}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            <div>
              <button
                type="submit"
                className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                {authMode === 'login' ? 'Sign In' : 'Sign Up'}
              </button>
            </div>
            <div className="text-center">
              <button
                type="button"
                onClick={() => setAuthMode(authMode === 'login' ? 'signup' : 'login')}
                className="text-blue-600 hover:text-blue-500"
              >
                {authMode === 'login' ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
              </button>
            </div>
            <div className="text-center">
              <button
                type="button"
                onClick={() => setCurrentView('home')}
                className="text-gray-600 hover:text-gray-500"
              >
                ← Back to Home
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  }

  // Main App (Authenticated Views)
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-8">
              <img 
                src="https://www.getdone.ch/web/image/3294-6928ca51/black_bg.png" 
                alt="GetDone Logo" 
                className="h-8 w-auto"
              />
              <div className="flex space-x-6">
                <button
                  onClick={() => setCurrentView('marketplace')}
                  className={`px-4 py-2 rounded-lg font-medium ${currentView === 'marketplace' ? 'bg-blue-100 text-blue-700' : 'text-gray-600 hover:text-gray-900'}`}
                >
                  Marketplace
                </button>
                <button
                  onClick={() => setCurrentView('bookings')}
                  className={`px-4 py-2 rounded-lg font-medium ${currentView === 'bookings' ? 'bg-blue-100 text-blue-700' : 'text-gray-600 hover:text-gray-900'}`}
                >
                  My Bookings
                </button>
                <button
                  onClick={() => setCurrentView('providers')}
                  className={`px-4 py-2 rounded-lg font-medium ${currentView === 'providers' ? 'bg-blue-100 text-blue-700' : 'text-gray-600 hover:text-gray-900'}`}
                >
                  Service Partners
                </button>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-gray-700">Welcome, {user?.full_name}</span>
              <span className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded-full">{user?.role}</span>
              <button
                onClick={handleLogout}
                className="text-gray-600 hover:text-gray-900"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Marketplace View */}
      {currentView === 'marketplace' && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-4">Robot Marketplace</h1>
            <p className="text-gray-600">Discover the perfect robotic solution for your business</p>
          </div>

          {/* Category Filter */}
          <div className="mb-8">
            <div className="flex flex-wrap gap-4">
              {categories.map(category => (
                <button
                  key={category.id}
                  onClick={() => setSelectedCategory(category.id)}
                  className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-colors ${
                    selectedCategory === category.id
                      ? 'bg-blue-600 text-white'
                      : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
                  }`}
                >
                  <span>{category.icon}</span>
                  <span>{category.name}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Robot Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredRobots.map(robot => (
              <div key={robot.id} className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow">
                <img 
                  src={robot.image_url} 
                  alt={robot.name}
                  className="h-48 w-full object-contain bg-gray-50 p-4"
                />
                <div className="p-6">
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="text-xl font-bold text-gray-900">{robot.name}</h3>
                    <span className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded-full">
                      {robot.category}
                    </span>
                  </div>
                  <p className="text-gray-600 mb-4">{robot.description}</p>
                  <div className="mb-4">
                    <p className="text-lg font-semibold text-green-600">{robot.price_range}</p>
                  </div>
                  <div className="mb-4">
                    <p className="text-sm text-gray-500 mb-2">Key Features:</p>
                    <div className="flex flex-wrap gap-1">
                      {robot.features.slice(0, 2).map((feature, index) => (
                        <span key={index} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded">
                          {feature}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => createBooking(robot.id, 'demo')}
                      className="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-lg font-medium transition-colors"
                    >
                      Book Demo
                    </button>
                    <button
                      onClick={() => {
                        setSelectedRobot(robot);
                        setCurrentView('robot-details');
                      }}
                      className="flex-1 border border-blue-600 text-blue-600 hover:bg-blue-50 py-2 px-4 rounded-lg font-medium transition-colors"
                    >
                      View Details
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Robot Details View */}
      {currentView === 'robot-details' && selectedRobot && (
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <button
            onClick={() => setCurrentView('marketplace')}
            className="mb-6 text-blue-600 hover:text-blue-800 font-medium"
          >
            ← Back to Marketplace
          </button>
          
          <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 p-8">
              <div>
                <img 
                  src={selectedRobot.image_url} 
                  alt={selectedRobot.name}
                  className="w-full h-80 object-contain bg-gray-50 rounded-lg"
                />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-900 mb-4">{selectedRobot.name}</h1>
                <p className="text-gray-600 mb-6">{selectedRobot.description}</p>
                
                <div className="mb-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">Price Range</h3>
                  <p className="text-2xl font-bold text-green-600">{selectedRobot.price_range}</p>
                </div>

                <div className="mb-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">Specifications</h3>
                  <div className="space-y-2">
                    {Object.entries(selectedRobot.specifications).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="text-gray-600 capitalize">{key.replace('_', ' ')}:</span>
                        <span className="font-medium">{value}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="mb-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">Applications</h3>
                  <div className="flex flex-wrap gap-2">
                    {selectedRobot.applications.map((app, index) => (
                      <span key={index} className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm">
                        {app}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="space-y-3">
                  <button
                    onClick={() => createBooking(selectedRobot.id, 'demo')}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 px-6 rounded-lg font-medium transition-colors"
                  >
                    Schedule Demo
                  </button>
                  <button
                    onClick={() => createBooking(selectedRobot.id, 'installation')}
                    className="w-full bg-green-600 hover:bg-green-700 text-white py-3 px-6 rounded-lg font-medium transition-colors"
                  >
                    Request Installation Quote
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Bookings View */}
      {currentView === 'bookings' && (
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">My Bookings</h1>
          
          {bookings.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500 text-lg">No bookings yet. Start by exploring our robot marketplace!</p>
              <button
                onClick={() => setCurrentView('marketplace')}
                className="mt-4 bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors"
              >
                Browse Robots
              </button>
            </div>
          ) : (
            <div className="space-y-6">
              {bookings.map(booking => (
                <div key={booking.id} className="bg-white rounded-lg shadow-sm p-6 border border-gray-200">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {booking.service_type.charAt(0).toUpperCase() + booking.service_type.slice(1)} Service
                      </h3>
                      <p className="text-gray-600">Booking ID: {booking.id}</p>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      booking.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                      booking.status === 'accepted' ? 'bg-green-100 text-green-800' :
                      booking.status === 'completed' ? 'bg-blue-100 text-blue-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {booking.status.charAt(0).toUpperCase() + booking.status.slice(1)}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500">Requested Date</p>
                      <p className="font-medium">{new Date(booking.requested_date).toLocaleDateString()}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">Location</p>
                      <p className="font-medium">{booking.location}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">Created</p>
                      <p className="font-medium">{new Date(booking.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                  {booking.requirements && (
                    <div className="mt-4">
                      <p className="text-gray-500 text-sm">Requirements</p>
                      <p className="text-gray-900">{booking.requirements}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Service Providers View */}
      {currentView === 'providers' && (
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-8">Certified Service Partners</h1>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {serviceProviders.map(provider => (
              <div key={provider.id} className="bg-white rounded-xl shadow-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-xl font-bold text-gray-900">{provider.company_name}</h3>
                  <div className="flex items-center">
                    <span className="text-yellow-400">★</span>
                    <span className="ml-1 font-medium">{provider.rating}</span>
                  </div>
                </div>
                
                <p className="text-gray-600 mb-4">{provider.location}</p>
                
                <div className="mb-4">
                  <h4 className="font-semibold text-gray-900 mb-2">Services</h4>
                  <div className="flex flex-wrap gap-2">
                    {provider.services.map((service, index) => (
                      <span key={index} className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm">
                        {service}
                      </span>
                    ))}
                  </div>
                </div>
                
                <div className="mb-4">
                  <h4 className="font-semibold text-gray-900 mb-2">Certifications</h4>
                  <div className="space-y-1">
                    {provider.certifications.map((cert, index) => (
                      <div key={index} className="flex items-center text-sm text-gray-600">
                        <span className="text-green-500 mr-2">✓</span>
                        {cert}
                      </div>
                    ))}
                  </div>
                </div>
                
                <button
                  className={`w-full py-2 px-4 rounded-lg font-medium transition-colors ${
                    provider.availability 
                      ? 'bg-green-600 hover:bg-green-700 text-white' 
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  }`}
                  disabled={!provider.availability}
                >
                  {provider.availability ? 'Contact Partner' : 'Currently Unavailable'}
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;