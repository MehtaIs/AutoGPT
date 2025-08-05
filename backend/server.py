from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import jwt
import bcrypt
import os
from pymongo import MongoClient
import uuid
from enum import Enum

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URL)
db = client.robotics_platform

# Collections
users_collection = db.users
robots_collection = db.robots
bookings_collection = db.bookings
service_providers_collection = db.service_providers

# JWT configuration
SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()

class UserRole(str, Enum):
    BUYER = "buyer"
    SERVICE_PROVIDER = "service_provider"
    MANUFACTURER = "manufacturer"

class UserSignup(BaseModel):
    email: str
    password: str
    full_name: str
    role: UserRole
    company_name: Optional[str] = None
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class Robot(BaseModel):
    id: str
    name: str
    manufacturer: str
    category: str
    description: str
    image_url: str
    specifications: Dict[str, Any]
    price_range: str
    applications: List[str]
    features: List[str]

class ServiceProvider(BaseModel):
    id: str
    user_id: str
    company_name: str
    services: List[str]
    location: str
    rating: float
    certifications: List[str]
    availability: bool

class BookingRequest(BaseModel):
    robot_id: str
    service_type: str  # "demo", "installation", "maintenance", "repair"
    preferred_date: str
    location: str
    requirements: str

class Booking(BaseModel):
    id: str
    buyer_id: str
    service_provider_id: Optional[str]
    robot_id: str
    service_type: str
    status: str  # "pending", "accepted", "completed", "cancelled"
    requested_date: str
    location: str
    requirements: str
    created_at: str

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# Initialize robots data with real Pudu robots
def init_robots():
    if robots_collection.count_documents({}) == 0:
        sample_robots = [
            {
                "id": str(uuid.uuid4()),
                "name": "PUDU CC1 Pro",
                "manufacturer": "Pudu Robotics",
                "category": "cleaning",
                "description": "AI-powered Autonomous Cleaning Robot designed for large commercial spaces",
                "image_url": "https://cdn.pudutech.com/nav_product_cc1_Pro_7de75f36ae.png",
                "specifications": {
                    "cleaning_width": "60cm",
                    "battery_life": "6-8 hours",
                    "navigation": "AI-powered SLAM",
                    "water_tank": "15L clean + 15L waste",
                    "surface_types": "Hard floors, carpets"
                },
                "price_range": "CHF 25,000 - 35,000",
                "applications": ["Office buildings", "Hospitals", "Hotels", "Shopping centers"],
                "features": ["Autonomous navigation", "Smart obstacle avoidance", "App control", "Multi-floor mapping"]
            },
            {
                "id": str(uuid.uuid4()),
                "name": "PUDU MT1 Vac",
                "manufacturer": "Pudu Robotics",
                "category": "cleaning",
                "description": "AI-powered Robotic Sweeper & Vacuum for industrial facilities",
                "image_url": "https://cdn.pudutech.com/nav_MT_1_Vac_ad6172aa60.png",
                "specifications": {
                    "cleaning_width": "80cm",
                    "battery_life": "8-10 hours",
                    "dust_capacity": "50L",
                    "navigation": "3D LiDAR + Vision",
                    "max_speed": "1.5 m/s"
                },
                "price_range": "CHF 30,000 - 40,000",
                "applications": ["Warehouses", "Factories", "Large retail spaces", "Airports"],
                "features": ["Heavy-duty cleaning", "Large debris collection", "GPS tracking", "Fleet management"]
            },
            {
                "id": str(uuid.uuid4()),
                "name": "BellaBot Pro",
                "manufacturer": "Pudu Robotics",
                "category": "service",
                "description": "Premium Delivery & Advertising Robot for hospitality",
                "image_url": "https://cdn.pudutech.com/nav_product_bella_pro_816bfa936e.png",
                "specifications": {
                    "payload": "40kg",
                    "battery_life": "12-16 hours",
                    "speed": "1.2 m/s",
                    "trays": "4 levels",
                    "display": "10.1 inch touchscreen"
                },
                "price_range": "CHF 20,000 - 28,000",
                "applications": ["Restaurants", "Hotels", "Cafes", "Event venues"],
                "features": ["Voice interaction", "Facial recognition", "Promotional display", "Food delivery"]
            },
            {
                "id": str(uuid.uuid4()),
                "name": "FlashBot Max",
                "manufacturer": "Pudu Robotics",
                "category": "delivery",
                "description": "Building Delivery Expert for office environments",
                "image_url": "https://cdn.pudutech.com/nav_flashbot_new_e3c621b5fd.png",
                "specifications": {
                    "payload": "50kg",
                    "battery_life": "10-12 hours",
                    "compartments": "Secure locked compartments",
                    "elevator_integration": "Yes",
                    "security": "Access control & monitoring"
                },
                "price_range": "CHF 35,000 - 45,000",
                "applications": ["Office buildings", "Hospitals", "Corporate campuses", "Co-working spaces"],
                "features": ["Multi-floor navigation", "Secure delivery", "Elevator integration", "Real-time tracking"]
            },
            {
                "id": str(uuid.uuid4()),
                "name": "PUDU T600",
                "manufacturer": "Pudu Robotics",
                "category": "industrial",
                "description": "Heavy-payload Industrial Delivery Robot for manufacturing",
                "image_url": "https://cdn.pudutech.com/nav_product_T600_536ed98413.png",
                "specifications": {
                    "payload": "600kg",
                    "battery_life": "8-10 hours",
                    "platform_size": "1200x800mm",
                    "safety": "360° safety sensors",
                    "integration": "ERP/WMS compatible"
                },
                "price_range": "CHF 60,000 - 80,000",
                "applications": ["Manufacturing", "Warehouses", "Logistics centers", "Automotive plants"],
                "features": ["Heavy payload capacity", "Industrial-grade durability", "Fleet coordination", "Safety compliance"]
            },
            {
                "id": str(uuid.uuid4()),
                "name": "KettyBot Pro",
                "manufacturer": "Pudu Robotics",
                "category": "marketing",
                "description": "Flexible Multitasker for customer engagement and marketing",
                "image_url": "https://cdn.pudutech.com/nav_product_kettybotpro_64d5202d1a.png",
                "specifications": {
                    "display": "21.5 inch HD screen",
                    "battery_life": "12-15 hours",
                    "height": "1.29m",
                    "interaction": "Voice + touch",
                    "cameras": "Multiple HD cameras"
                },
                "price_range": "CHF 25,000 - 32,000",
                "applications": ["Retail stores", "Trade shows", "Museums", "Shopping malls"],
                "features": ["Interactive advertising", "Customer guidance", "Data collection", "Promotional campaigns"]
            }
        ]
        robots_collection.insert_many(sample_robots)

# Initialize service providers
def init_service_providers():
    if service_providers_collection.count_documents({}) == 0:
        sample_providers = [
            {
                "id": str(uuid.uuid4()),
                "user_id": "provider_1",
                "company_name": "Swiss RoboTech Solutions",
                "services": ["Installation", "Maintenance", "Training", "Technical Support"],
                "location": "Zurich, Switzerland",
                "rating": 4.8,
                "certifications": ["Pudu Certified", "ISO 9001", "Swiss Safety Standards"],
                "availability": True
            },
            {
                "id": str(uuid.uuid4()),
                "user_id": "provider_2", 
                "company_name": "Alpine Automation Services",
                "services": ["Installation", "Repair", "Upgrades", "Consultation"],
                "location": "Geneva, Switzerland",
                "rating": 4.6,
                "certifications": ["Pudu Certified", "CE Compliance", "Swiss Technical Standards"],
                "availability": True
            },
            {
                "id": str(uuid.uuid4()),
                "user_id": "provider_3",
                "company_name": "Precision Robotics Basel",
                "services": ["Maintenance", "Emergency Repair", "System Integration"],
                "location": "Basel, Switzerland", 
                "rating": 4.9,
                "certifications": ["Pudu Certified", "Industrial Safety", "Quality Assurance"],
                "availability": True
            }
        ]
        service_providers_collection.insert_many(sample_providers)

# Initialize data on startup
init_robots()
init_service_providers()

@app.get("/")
async def root():
    return {"message": "Swiss Robotics B2B Platform API"}

# Authentication endpoints
@app.post("/api/auth/signup")
async def signup(user_data: UserSignup):
    # Check if user exists
    if users_collection.find_one({"email": user_data.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    hashed_password = bcrypt.hashpw(user_data.password.encode('utf-8'), bcrypt.gensalt())
    
    # Create user
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": user_data.email,
        "password": hashed_password,
        "full_name": user_data.full_name,
        "role": user_data.role,
        "company_name": user_data.company_name,
        "phone": user_data.phone,
        "created_at": datetime.utcnow().isoformat()
    }
    
    users_collection.insert_one(user_doc)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_id, "role": user_data.role})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "role": user_data.role,
            "company_name": user_data.company_name
        }
    }

@app.post("/api/auth/login")
async def login(login_data: UserLogin):
    user = users_collection.find_one({"email": login_data.email})
    if not user or not bcrypt.checkpw(login_data.password.encode('utf-8'), user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user["id"], "role": user["role"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "company_name": user.get("company_name")
        }
    }

# Robot endpoints
@app.get("/api/robots")
async def get_robots(category: Optional[str] = None):
    query = {}
    if category:
        query["category"] = category
    
    robots = list(robots_collection.find(query, {"_id": 0}))
    return robots

@app.get("/api/robots/{robot_id}")
async def get_robot(robot_id: str):
    robot = robots_collection.find_one({"id": robot_id}, {"_id": 0})
    if not robot:
        raise HTTPException(status_code=404, detail="Robot not found")
    return robot

# Service provider endpoints
@app.get("/api/service-providers")
async def get_service_providers():
    providers = list(service_providers_collection.find({}, {"_id": 0}))
    return providers

# Booking endpoints
@app.post("/api/bookings")
async def create_booking(booking_data: BookingRequest, user_id: str = Depends(verify_token)):
    booking_id = str(uuid.uuid4())
    booking = {
        "id": booking_id,
        "buyer_id": user_id,
        "service_provider_id": None,
        "robot_id": booking_data.robot_id,
        "service_type": booking_data.service_type,
        "status": "pending",
        "requested_date": booking_data.preferred_date,
        "location": booking_data.location,
        "requirements": booking_data.requirements,
        "created_at": datetime.utcnow().isoformat()
    }
    
    bookings_collection.insert_one(booking)
    return {"message": "Booking created successfully", "booking_id": booking_id}

@app.get("/api/bookings")
async def get_bookings(user_id: str = Depends(verify_token)):
    bookings = list(bookings_collection.find({"buyer_id": user_id}, {"_id": 0}))
    return bookings

@app.put("/api/bookings/{booking_id}/accept")
async def accept_booking(booking_id: str, user_id: str = Depends(verify_token)):
    # For demo purposes, any authenticated user can accept bookings
    result = bookings_collection.update_one(
        {"id": booking_id},
        {"$set": {"status": "accepted", "service_provider_id": user_id}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return {"message": "Booking accepted successfully"}

# AI recommendation endpoints (mock responses)
@app.get("/api/recommendations/robots/{user_id}")
async def get_robot_recommendations(user_id: str):
    # Mock AI recommendations
    recommendations = [
        {
            "robot_id": "1",
            "name": "PUDU CC1 Pro",
            "match_score": 95,
            "reason": "Perfect for your office cleaning needs with autonomous navigation"
        },
        {
            "robot_id": "2", 
            "name": "BellaBot Pro",
            "match_score": 88,
            "reason": "Ideal for hospitality service automation and customer engagement"
        }
    ]
    return {"recommendations": recommendations}

@app.post("/api/ai/match-service-provider")
async def match_service_provider(booking_data: dict):
    # Mock AI service provider matching
    best_match = {
        "provider_id": "provider_1",
        "company_name": "Swiss RoboTech Solutions",
        "match_score": 92,
        "availability": "Available next week",
        "estimated_cost": "CHF 1,200 - 1,500",
        "reason": "Specialized in your robot type with excellent ratings in your area"
    }
    return {"best_match": best_match}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)