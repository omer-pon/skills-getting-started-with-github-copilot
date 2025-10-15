"""
Test static file serving and frontend-related functionality.
"""

import pytest
from fastapi import status


class TestStaticFiles:
    """Tests for static file serving."""
    
    def test_static_index_html_accessible(self, client):
        """Test that the main HTML page is accessible."""
        response = client.get("/static/index.html")
        
        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers.get("content-type", "")
        
        # Check that it contains expected content
        content = response.text
        assert "Mergington High School" in content
        assert "Extracurricular Activities" in content
    
    def test_static_css_accessible(self, client):
        """Test that CSS files are accessible."""
        response = client.get("/static/styles.css")
        
        assert response.status_code == status.HTTP_200_OK
        assert "text/css" in response.headers.get("content-type", "")
    
    def test_static_js_accessible(self, client):
        """Test that JavaScript files are accessible."""
        response = client.get("/static/app.js")
        
        assert response.status_code == status.HTTP_200_OK
        # Check for JavaScript-related content types
        content_type = response.headers.get("content-type", "")
        assert any(js_type in content_type for js_type in ["javascript", "application/javascript", "text/javascript"])
    
    def test_static_nonexistent_file(self, client):
        """Test that non-existent static files return 404."""
        response = client.get("/static/nonexistent.txt")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND