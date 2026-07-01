#!/bin/bash
# Test requests for the Autonomous AI Agent API
# Usage: bash test_requests.sh

API_URL="http://localhost:8000"
OUTPUT_DIR="test_results"

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "=========================================="
echo "Autonomous AI Agent - Test Requests"
echo "=========================================="
echo ""

# Test 1: Health Check
echo "TEST 1: Health Check"
echo "-------------------"
curl -s -X GET "$API_URL/health" | jq . > "$OUTPUT_DIR/health_check.json"
cat "$OUTPUT_DIR/health_check.json"
echo ""

# Test 2: Simple Business Request
echo "TEST 2: Simple Business Request"
echo "-------------------------------"
echo "Request: Create a business proposal for a mobile app development project"
curl -s -X POST "$API_URL/agent" \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a business proposal for a mobile app development project. Budget is $150,000, timeline is 6 months, team size is 6 developers, and target audience is enterprise customers in the financial sector."
  }' | jq . > "$OUTPUT_DIR/simple_request_response.json"
cat "$OUTPUT_DIR/simple_request_response.json"
echo ""

# Test 3: Complex Multi-Step Request
echo "TEST 3: Complex Multi-Step Request"
echo "-----------------------------------"
echo "Request: Complex business requirements with multiple deliverables"
curl -s -X POST "$API_URL/agent" \
  -H "Content-Type: application/json" \
  -d '{
    "request": "I need comprehensive documentation for our Q3 platform migration project. We have an 8-person engineering team, a $250,000 budget, and 12 weeks to complete. The goal is to reduce system latency by 50% and achieve 99.9% uptime SLA. Please create a project plan with milestones, a technical design document outlining our microservices architecture transition, and a business proposal highlighting the ROI and risk mitigation strategies. We are migrating from a monolithic Node.js application to a distributed Kubernetes-based system."
  }' | jq . > "$OUTPUT_DIR/complex_request_response.json"
cat "$OUTPUT_DIR/complex_request_response.json"
echo ""

# Test 4: Meeting Minutes Request
echo "TEST 4: Meeting Minutes Request"
echo "--------------------------------"
echo "Request: Create meeting minutes from executive sync"
curl -s -X POST "$API_URL/agent" \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Generate meeting minutes for an executive sync discussing Q2 performance review. Attendees include CEO, CFO, CTO, and VP of Sales. Key topics: revenue targets exceeded by 15%, product roadmap for H2, hiring plans, and market expansion into APAC region."
  }' | jq . > "$OUTPUT_DIR/meeting_minutes_response.json"
cat "$OUTPUT_DIR/meeting_minutes_response.json"
echo ""

# Test 5: Technical Specification Request
echo "TEST 5: Technical Specification Request"
echo "---------------------------------------"
echo "Request: Create a product specification"
curl -s -X POST "$API_URL/agent" \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a detailed product specification for a new real-time collaboration tool. It should support live document editing for up to 50 concurrent users, have video conferencing capabilities, support markdown and rich text, include permission-based access control, and integrate with Slack and Microsoft Teams."
  }' | jq . > "$OUTPUT_DIR/product_spec_response.json"
cat "$OUTPUT_DIR/product_spec_response.json"
echo ""

echo "=========================================="
echo "Test Complete!"
echo "=========================================="
echo "Results saved in: $OUTPUT_DIR/"
echo ""
echo "Generated documents are located in: outputs/"
ls -lah outputs/ 2>/dev/null || echo "No documents generated yet"
