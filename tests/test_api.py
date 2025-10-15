"""
Test the main API endpoints for the Mergington High School Activities system.
"""

import pytest
from fastapi import status


class TestActivitiesEndpoint:
    """Tests for the GET /activities endpoint."""
    
    def test_get_activities_success(self, client):
        """Test that we can retrieve all activities successfully."""
        response = client.get("/activities")
        
        assert response.status_code == status.HTTP_200_OK
        activities = response.json()
        
        # Check that we have the expected activities
        assert isinstance(activities, dict)
        assert len(activities) >= 3  # We know we have at least Chess Club, Programming Class, Gym Class
        
        # Check specific activities exist
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities
        
    def test_get_activities_structure(self, client):
        """Test that activities have the correct structure."""
        response = client.get("/activities")
        activities = response.json()
        
        # Test structure of first activity
        chess_club = activities["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        
        # Check data types
        assert isinstance(chess_club["description"], str)
        assert isinstance(chess_club["schedule"], str)
        assert isinstance(chess_club["max_participants"], int)
        assert isinstance(chess_club["participants"], list)


class TestSignupEndpoint:
    """Tests for the POST /activities/{activity_name}/signup endpoint."""
    
    def test_signup_success(self, client, test_student_email):
        """Test successful signup for an activity."""
        activity_name = "Chess Club"
        response = client.post(f"/activities/{activity_name}/signup?email={test_student_email}")
        
        assert response.status_code == status.HTTP_200_OK
        result = response.json()
        assert "message" in result
        assert test_student_email in result["message"]
        assert activity_name in result["message"]
        
        # Verify the student was actually added
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert test_student_email in activities[activity_name]["participants"]
    
    def test_signup_nonexistent_activity(self, client, test_student_email):
        """Test signup for a non-existent activity."""
        response = client.post(f"/activities/Nonexistent Activity/signup?email={test_student_email}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        result = response.json()
        assert "detail" in result
        assert "Activity not found" in result["detail"]
    
    def test_signup_duplicate_registration(self, client):
        """Test that a student cannot register twice for the same activity."""
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"  # Already registered in Chess Club
        
        response = client.post(f"/activities/{activity_name}/signup?email={existing_email}")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        result = response.json()
        assert "detail" in result
        assert "already signed up" in result["detail"].lower()
    
    def test_signup_url_encoding(self, client, test_student_email):
        """Test signup with URL-encoded activity names."""
        activity_name = "Programming Class"
        encoded_name = "Programming%20Class"
        
        response = client.post(f"/activities/{encoded_name}/signup?email={test_student_email}")
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify the student was added to the correct activity
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert test_student_email in activities[activity_name]["participants"]


class TestUnregisterEndpoint:
    """Tests for the DELETE /activities/{activity_name}/unregister endpoint."""
    
    def test_unregister_success(self, client):
        """Test successful unregistration from an activity."""
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"  # Already registered in Chess Club
        
        response = client.delete(f"/activities/{activity_name}/unregister?email={existing_email}")
        
        assert response.status_code == status.HTTP_200_OK
        result = response.json()
        assert "message" in result
        assert existing_email in result["message"]
        assert activity_name in result["message"]
        
        # Verify the student was actually removed
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert existing_email not in activities[activity_name]["participants"]
    
    def test_unregister_nonexistent_activity(self, client, test_student_email):
        """Test unregistration from a non-existent activity."""
        response = client.delete(f"/activities/Nonexistent Activity/unregister?email={test_student_email}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        result = response.json()
        assert "detail" in result
        assert "Activity not found" in result["detail"]
    
    def test_unregister_not_registered_student(self, client, test_student_email):
        """Test unregistration of a student who is not registered."""
        activity_name = "Chess Club"
        
        response = client.delete(f"/activities/{activity_name}/unregister?email={test_student_email}")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        result = response.json()
        assert "detail" in result
        assert "not registered" in result["detail"].lower()
    
    def test_unregister_url_encoding(self, client):
        """Test unregistration with URL-encoded activity names."""
        activity_name = "Programming Class"
        encoded_name = "Programming%20Class"
        existing_email = "emma@mergington.edu"  # Already registered in Programming Class
        
        response = client.delete(f"/activities/{encoded_name}/unregister?email={existing_email}")
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify the student was removed from the correct activity
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert existing_email not in activities[activity_name]["participants"]


class TestRootEndpoint:
    """Tests for the root endpoint redirection."""
    
    def test_root_redirect(self, client):
        """Test that root endpoint redirects to static files."""
        response = client.get("/", follow_redirects=False)
        
        assert response.status_code == status.HTTP_307_TEMPORARY_REDIRECT
        assert "/static/index.html" in response.headers["location"]


class TestIntegrationScenarios:
    """Integration tests that combine multiple operations."""
    
    def test_signup_and_unregister_flow(self, client, test_student_email):
        """Test the complete flow of signing up and then unregistering."""
        activity_name = "Science Club"
        
        # First, signup the student
        signup_response = client.post(f"/activities/{activity_name}/signup?email={test_student_email}")
        assert signup_response.status_code == status.HTTP_200_OK
        
        # Verify they're registered
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert test_student_email in activities[activity_name]["participants"]
        
        # Now unregister them
        unregister_response = client.delete(f"/activities/{activity_name}/unregister?email={test_student_email}")
        assert unregister_response.status_code == status.HTTP_200_OK
        
        # Verify they're no longer registered
        final_activities_response = client.get("/activities")
        final_activities = final_activities_response.json()
        assert test_student_email not in final_activities[activity_name]["participants"]
    
    def test_multiple_students_same_activity(self, client):
        """Test multiple students can register for the same activity."""
        activity_name = "Art Workshop"
        students = ["student1@mergington.edu", "student2@mergington.edu", "student3@mergington.edu"]
        
        # Register multiple students
        for student in students:
            response = client.post(f"/activities/{activity_name}/signup?email={student}")
            assert response.status_code == status.HTTP_200_OK
        
        # Verify all are registered
        activities_response = client.get("/activities")
        activities = activities_response.json()
        for student in students:
            assert student in activities[activity_name]["participants"]
    
    def test_participant_count_consistency(self, client, test_student_email):
        """Test that participant counts remain consistent after operations."""
        activity_name = "Drama Club"
        
        # Get initial count
        initial_response = client.get("/activities")
        initial_activities = initial_response.json()
        initial_count = len(initial_activities[activity_name]["participants"])
        
        # Add a student
        signup_response = client.post(f"/activities/{activity_name}/signup?email={test_student_email}")
        assert signup_response.status_code == status.HTTP_200_OK
        
        # Check count increased
        after_signup_response = client.get("/activities")
        after_signup_activities = after_signup_response.json()
        after_signup_count = len(after_signup_activities[activity_name]["participants"])
        assert after_signup_count == initial_count + 1
        
        # Remove the student
        unregister_response = client.delete(f"/activities/{activity_name}/unregister?email={test_student_email}")
        assert unregister_response.status_code == status.HTTP_200_OK
        
        # Check count returned to original
        final_response = client.get("/activities")
        final_activities = final_response.json()
        final_count = len(final_activities[activity_name]["participants"])
        assert final_count == initial_count