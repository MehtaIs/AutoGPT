#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Swiss B2B Robotics Platform
Tests all authentication, robot marketplace, booking, and AI recommendation endpoints
"""

import requests
import json
import sys
from datetime import datetime

# Backend URL from frontend environment
BACKEND_URL = "https://0f08adde-68b1-4863-89ea-1a5f25a69373.preview.emergentagent.com/api"

class RoboticsAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.auth_token = None
        self.test_user_id = None
        self.test_robot_id = None
        self.test_booking_id = None
        self.results = {
            "authentication": {"passed": 0, "failed": 0, "details": []},
            "robots": {"passed": 0, "failed": 0, "details": []},
            "service_providers": {"passed": 0, "failed": 0, "details": []},
            "bookings": {"passed": 0, "failed": 0, "details": []},
            "ai_recommendations": {"passed": 0, "failed": 0, "details": []}
        }

    def log_result(self, category, test_name, success, details=""):
        """Log test result"""
        if success:
            self.results[category]["passed"] += 1
            status = "✅ PASS"
        else:
            self.results[category]["failed"] += 1
            status = "❌ FAIL"
        
        self.results[category]["details"].append(f"{status}: {test_name} - {details}")
        print(f"{status}: {test_name} - {details}")

    def test_user_authentication(self):
        """Test user signup and login functionality"""
        print("\n=== Testing User Authentication System ===")
        
        # Test 1: User Signup with buyer role
        signup_data = {
            "email": "john.mueller@swisstech.ch",
            "password": "SecurePass123!",
            "full_name": "John Mueller",
            "role": "buyer",
            "company_name": "Swiss Tech Solutions AG",
            "phone": "+41 44 123 4567"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/auth/signup", json=signup_data)
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data and "user" in data:
                    self.auth_token = data["access_token"]
                    self.test_user_id = data["user"]["id"]
                    self.log_result("authentication", "User Signup (Buyer)", True, 
                                  f"User created with ID: {self.test_user_id}")
                else:
                    self.log_result("authentication", "User Signup (Buyer)", False, 
                                  "Missing access_token or user in response")
            else:
                self.log_result("authentication", "User Signup (Buyer)", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("authentication", "User Signup (Buyer)", False, f"Exception: {str(e)}")

        # Test 2: User Login
        login_data = {
            "email": "john.mueller@swisstech.ch",
            "password": "SecurePass123!"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/auth/login", json=login_data)
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data and data["user"]["role"] == "buyer":
                    self.auth_token = data["access_token"]
                    self.log_result("authentication", "User Login", True, 
                                  f"Login successful for role: {data['user']['role']}")
                else:
                    self.log_result("authentication", "User Login", False, 
                                  "Invalid response structure")
            else:
                self.log_result("authentication", "User Login", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("authentication", "User Login", False, f"Exception: {str(e)}")

        # Test 3: Service Provider Signup
        provider_signup = {
            "email": "maria.weber@alpinetech.ch",
            "password": "ProviderPass456!",
            "full_name": "Maria Weber",
            "role": "service_provider",
            "company_name": "Alpine Tech Services GmbH",
            "phone": "+41 22 987 6543"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/auth/signup", json=provider_signup)
            if response.status_code == 200:
                data = response.json()
                if data["user"]["role"] == "service_provider":
                    self.log_result("authentication", "Service Provider Signup", True, 
                                  f"Provider created: {data['user']['company_name']}")
                else:
                    self.log_result("authentication", "Service Provider Signup", False, 
                                  "Incorrect role in response")
            else:
                self.log_result("authentication", "Service Provider Signup", False, 
                              f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("authentication", "Service Provider Signup", False, f"Exception: {str(e)}")

        # Test 4: Invalid Login
        try:
            invalid_login = {"email": "invalid@test.com", "password": "wrongpass"}
            response = self.session.post(f"{BACKEND_URL}/auth/login", json=invalid_login)
            if response.status_code == 401:
                self.log_result("authentication", "Invalid Login Rejection", True, 
                              "Correctly rejected invalid credentials")
            else:
                self.log_result("authentication", "Invalid Login Rejection", False, 
                              f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_result("authentication", "Invalid Login Rejection", False, f"Exception: {str(e)}")

    def test_robot_marketplace(self):
        """Test robot marketplace API endpoints"""
        print("\n=== Testing Robot Marketplace API ===")
        
        # Test 1: Get all robots
        try:
            response = self.session.get(f"{BACKEND_URL}/robots")
            if response.status_code == 200:
                robots = response.json()
                if isinstance(robots, list) and len(robots) > 0:
                    self.test_robot_id = robots[0]["id"]
                    robot_names = [r["name"] for r in robots]
                    self.log_result("robots", "Get All Robots", True, 
                                  f"Retrieved {len(robots)} robots: {', '.join(robot_names[:3])}...")
                else:
                    self.log_result("robots", "Get All Robots", False, 
                                  "Empty or invalid robot list")
            else:
                self.log_result("robots", "Get All Robots", False, 
                              f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("robots", "Get All Robots", False, f"Exception: {str(e)}")

        # Test 2: Get robots by category
        categories = ["cleaning", "service", "delivery", "industrial", "marketing"]
        for category in categories:
            try:
                response = self.session.get(f"{BACKEND_URL}/robots?category={category}")
                if response.status_code == 200:
                    robots = response.json()
                    category_robots = [r for r in robots if r["category"] == category]
                    if len(category_robots) > 0:
                        self.log_result("robots", f"Filter by {category.title()}", True, 
                                      f"Found {len(category_robots)} {category} robots")
                    else:
                        self.log_result("robots", f"Filter by {category.title()}", True, 
                                      f"No {category} robots (valid response)")
                else:
                    self.log_result("robots", f"Filter by {category.title()}", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("robots", f"Filter by {category.title()}", False, f"Exception: {str(e)}")

        # Test 3: Get specific robot details
        if self.test_robot_id:
            try:
                response = self.session.get(f"{BACKEND_URL}/robots/{self.test_robot_id}")
                if response.status_code == 200:
                    robot = response.json()
                    required_fields = ["id", "name", "manufacturer", "category", "specifications", "price_range"]
                    if all(field in robot for field in required_fields):
                        self.log_result("robots", "Get Robot Details", True, 
                                      f"Retrieved details for {robot['name']}")
                    else:
                        missing = [f for f in required_fields if f not in robot]
                        self.log_result("robots", "Get Robot Details", False, 
                                      f"Missing fields: {missing}")
                else:
                    self.log_result("robots", "Get Robot Details", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("robots", "Get Robot Details", False, f"Exception: {str(e)}")

        # Test 4: Invalid robot ID
        try:
            response = self.session.get(f"{BACKEND_URL}/robots/invalid-id")
            if response.status_code == 404:
                self.log_result("robots", "Invalid Robot ID", True, 
                              "Correctly returned 404 for invalid robot ID")
            else:
                self.log_result("robots", "Invalid Robot ID", False, 
                              f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_result("robots", "Invalid Robot ID", False, f"Exception: {str(e)}")

    def test_service_providers(self):
        """Test service provider API"""
        print("\n=== Testing Service Provider Management ===")
        
        try:
            response = self.session.get(f"{BACKEND_URL}/service-providers")
            if response.status_code == 200:
                providers = response.json()
                if isinstance(providers, list) and len(providers) > 0:
                    # Check if providers have required fields
                    required_fields = ["id", "company_name", "services", "location", "rating", "certifications"]
                    valid_providers = []
                    for provider in providers:
                        if all(field in provider for field in required_fields):
                            valid_providers.append(provider["company_name"])
                    
                    if valid_providers:
                        self.log_result("service_providers", "Get Service Providers", True, 
                                      f"Retrieved {len(valid_providers)} providers: {', '.join(valid_providers)}")
                    else:
                        self.log_result("service_providers", "Get Service Providers", False, 
                                      "Providers missing required fields")
                else:
                    self.log_result("service_providers", "Get Service Providers", False, 
                                  "Empty or invalid provider list")
            else:
                self.log_result("service_providers", "Get Service Providers", False, 
                              f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("service_providers", "Get Service Providers", False, f"Exception: {str(e)}")

    def test_booking_system(self):
        """Test booking system endpoints"""
        print("\n=== Testing Booking System ===")
        
        if not self.auth_token:
            self.log_result("bookings", "Booking Tests", False, "No auth token available")
            return

        headers = {"Authorization": f"Bearer {self.auth_token}"}

        # Test 1: Create booking
        if self.test_robot_id:
            booking_data = {
                "robot_id": self.test_robot_id,
                "service_type": "demo",
                "preferred_date": "2024-02-15",
                "location": "Zurich, Switzerland",
                "requirements": "Need demonstration of cleaning capabilities for office building"
            }
            
            try:
                response = self.session.post(f"{BACKEND_URL}/bookings", json=booking_data, headers=headers)
                if response.status_code == 200:
                    data = response.json()
                    if "booking_id" in data:
                        self.test_booking_id = data["booking_id"]
                        self.log_result("bookings", "Create Booking", True, 
                                      f"Booking created with ID: {self.test_booking_id}")
                    else:
                        self.log_result("bookings", "Create Booking", False, 
                                      "Missing booking_id in response")
                else:
                    self.log_result("bookings", "Create Booking", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("bookings", "Create Booking", False, f"Exception: {str(e)}")

        # Test 2: Get user bookings
        try:
            response = self.session.get(f"{BACKEND_URL}/bookings", headers=headers)
            if response.status_code == 200:
                bookings = response.json()
                if isinstance(bookings, list):
                    self.log_result("bookings", "Get User Bookings", True, 
                                  f"Retrieved {len(bookings)} bookings")
                else:
                    self.log_result("bookings", "Get User Bookings", False, 
                                  "Invalid bookings response format")
            else:
                self.log_result("bookings", "Get User Bookings", False, 
                              f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("bookings", "Get User Bookings", False, f"Exception: {str(e)}")

        # Test 3: Accept booking
        if self.test_booking_id:
            try:
                response = self.session.put(f"{BACKEND_URL}/bookings/{self.test_booking_id}/accept", headers=headers)
                if response.status_code == 200:
                    self.log_result("bookings", "Accept Booking", True, 
                                  "Booking accepted successfully")
                else:
                    self.log_result("bookings", "Accept Booking", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("bookings", "Accept Booking", False, f"Exception: {str(e)}")

        # Test 4: Unauthorized booking access
        try:
            response = self.session.post(f"{BACKEND_URL}/bookings", json={"robot_id": "test"})
            if response.status_code == 401 or response.status_code == 403:
                self.log_result("bookings", "Unauthorized Access", True, 
                              "Correctly rejected unauthorized booking request")
            else:
                self.log_result("bookings", "Unauthorized Access", False, 
                              f"Expected 401/403, got {response.status_code}")
        except Exception as e:
            self.log_result("bookings", "Unauthorized Access", False, f"Exception: {str(e)}")

    def test_ai_recommendations(self):
        """Test AI recommendation endpoints"""
        print("\n=== Testing Mock AI Recommendations ===")
        
        # Test 1: Get robot recommendations
        if self.test_user_id:
            try:
                response = self.session.get(f"{BACKEND_URL}/recommendations/robots/{self.test_user_id}")
                if response.status_code == 200:
                    data = response.json()
                    if "recommendations" in data and isinstance(data["recommendations"], list):
                        recommendations = data["recommendations"]
                        if len(recommendations) > 0:
                            self.log_result("ai_recommendations", "Robot Recommendations", True, 
                                          f"Retrieved {len(recommendations)} robot recommendations")
                        else:
                            self.log_result("ai_recommendations", "Robot Recommendations", True, 
                                          "No recommendations (valid response)")
                    else:
                        self.log_result("ai_recommendations", "Robot Recommendations", False, 
                                      "Invalid recommendations response format")
                else:
                    self.log_result("ai_recommendations", "Robot Recommendations", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("ai_recommendations", "Robot Recommendations", False, f"Exception: {str(e)}")

        # Test 2: Match service provider
        try:
            match_data = {
                "robot_type": "cleaning",
                "location": "Zurich",
                "service_type": "installation"
            }
            response = self.session.post(f"{BACKEND_URL}/ai/match-service-provider", json=match_data)
            if response.status_code == 200:
                data = response.json()
                if "best_match" in data:
                    match = data["best_match"]
                    required_fields = ["provider_id", "company_name", "match_score"]
                    if all(field in match for field in required_fields):
                        self.log_result("ai_recommendations", "Service Provider Matching", True, 
                                      f"Matched provider: {match['company_name']}")
                    else:
                        self.log_result("ai_recommendations", "Service Provider Matching", False, 
                                      "Missing required fields in match response")
                else:
                    self.log_result("ai_recommendations", "Service Provider Matching", False, 
                                  "Missing best_match in response")
            else:
                self.log_result("ai_recommendations", "Service Provider Matching", False, 
                              f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("ai_recommendations", "Service Provider Matching", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting Comprehensive Backend API Testing")
        print(f"Backend URL: {BACKEND_URL}")
        print("=" * 60)
        
        self.test_user_authentication()
        self.test_robot_marketplace()
        self.test_service_providers()
        self.test_booking_system()
        self.test_ai_recommendations()
        
        self.print_summary()

    def print_summary(self):
        """Print test results summary"""
        print("\n" + "=" * 60)
        print("🏁 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            status = "✅" if failed == 0 else "❌"
            print(f"{status} {category.upper().replace('_', ' ')}: {passed} passed, {failed} failed")
            
            # Print details for failed tests
            if failed > 0:
                for detail in results["details"]:
                    if "❌ FAIL" in detail:
                        print(f"    {detail}")
        
        print("-" * 60)
        overall_status = "✅ ALL TESTS PASSED" if total_failed == 0 else f"❌ {total_failed} TESTS FAILED"
        print(f"OVERALL: {total_passed} passed, {total_failed} failed - {overall_status}")
        
        if total_failed > 0:
            print("\n⚠️  CRITICAL ISSUES FOUND - Review failed tests above")
            return False
        else:
            print("\n🎉 ALL BACKEND APIS WORKING CORRECTLY")
            return True

if __name__ == "__main__":
    tester = RoboticsAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)