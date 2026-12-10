
# API Documentation – KrishiSathi AI

## 1. Introduction

API (Application Programming Interface) allows different software components to communicate with each other.

In KrishiSathi AI, APIs will connect the React frontend with the FastAPI backend. They will help transfer user inputs, process agricultural information and return useful results.

This document provides a proposed structure for documenting the APIs required by the project.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Backend | FastAPI |
| Database | PostgreSQL |
| Machine Learning | TensorFlow, Keras, Scikit-learn |
| Image Processing | OpenCV |
| API Data Format | JSON |
| API Testing | Postman |

## 3. API Communication Flow

1. The user enters information or uploads an image through the frontend.
2. The frontend sends an API request to the backend.
3. The backend validates the received information.
4. The required processing or machine-learning model is executed.
5. The backend returns the result in JSON format.
6. The frontend displays the result to the user.

## 4. Proposed API Endpoints

The following endpoints are proposed for the major modules of KrishiSathi AI. Their actual implementation and routes will be confirmed during backend development.

### 4.1 Crop Disease Detection

**Purpose:** Identify possible crop diseases from uploaded leaf images.

- Method: POST
- Endpoint: `/api/disease/predict`
- Input: Crop leaf image.
- Content Type: multipart/form-data

**Expected Response:**

```json
{
  "success": true,
  "crop": "Tomato",
  "predicted_disease": "Early Blight",
  "confidence": 0.94,
  "recommendation": "Consult the recommended crop treatment guidance."
}
```

### 4.2 Crop Yield Prediction

**Purpose:** Estimate crop yield using agricultural and environmental information.

- Method: POST
- Endpoint: `/api/yield/predict`
- Input: Crop type, area, soil and weather information.

**Expected Response:**

```json
{
  "success": true,
  "crop": "Wheat",
  "predicted_yield": 35.5,
  "unit": "quintals per hectare"
}
```

### 4.3 Fertilizer Recommendation

**Purpose:** Suggest suitable fertilizer based on soil and crop information.

- Method: POST
- Endpoint: `/api/fertilizer/recommend`
- Input: Nitrogen, phosphorus, potassium, pH and crop type.

**Expected Response:**

```json
{
  "success": true,
  "crop": "Rice",
  "recommended_fertilizer": "Example fertilizer",
  "message": "Recommendation generated successfully."
}
```

### 4.4 Weather Advisory

**Purpose:** Provide weather-related information and agricultural guidance.

- Method: GET
- Endpoint: `/api/weather/advisory`
- Input: Location or district.

**Expected Response:**

```json
{
  "success": true,
  "location": "Bhopal",
  "temperature": 30,
  "humidity": 65,
  "rainfall": "Low",
  "advisory": "Check soil moisture before irrigation."
}
```

### 4.5 Market Price Intelligence

**Purpose:** Provide agricultural commodity price information.

- Method: GET
- Endpoint: `/api/market/prices`
- Input: Crop name and location.

**Expected Response:**

```json
{
  "success": true,
  "crop": "Wheat",
  "market": "Example Market",
  "price": 2500,
  "unit": "per quintal"
}
```

### 4.6 Profit Estimation

**Purpose:** Estimate possible agricultural profit using cost and expected revenue information.

- Method: POST
- Endpoint: `/api/profit/estimate`
- Input: Production quantity, selling price and farming expenses.

**Expected Response:**

```json
{
  "success": true,
  "total_cost": 20000,
  "estimated_revenue": 35000,
  "estimated_profit": 15000
}
```

### 4.7 Buyer Recommendations

**Purpose:** Help farmers identify potential buyers for their agricultural produce.

- Method: GET
- Endpoint: `/api/buyers/recommend`
- Input: Crop name and location.

**Expected Response:**

```json
{
  "success": true,
  "crop": "Wheat",
  "buyers": [
    {
      "buyer_name": "Example Buyer",
      "location": "Bhopal"
    }
  ]
}
```

### 4.8 Group Selling

**Purpose:** Support farmers in coordinating agricultural produce for collective selling.

- Method: POST
- Endpoint: `/api/group-selling/create`
- Input: Farmer details, crop type and quantity.

**Expected Response:**

```json
{
  "success": true,
  "message": "Group selling request created successfully."
}
```

## 5. HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve information |
| POST | Submit information or create a resource |
| PUT | Update an existing resource |
| DELETE | Remove a resource |

## 6. HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 400 | Bad request |
| 401 | Authentication required |
| 403 | Access forbidden |
| 404 | Resource not found |
| 422 | Input validation error |
| 500 | Internal server error |

## 7. Error Response Format

APIs should return meaningful error messages when a request cannot be processed.

**Example:**

```json
{
  "success": false,
  "error": {
    "code": 422,
    "message": "Invalid input data."
  }
}
```

## 8. API Security Considerations

1. Validate all user inputs before processing.
2. Use authentication and authorization where required.
3. Protect sensitive user information.
4. Apply secure file-upload validation.
5. Use HTTPS for communication in production.
6. Avoid exposing passwords, secret keys and internal errors.
7. Apply suitable access controls to API endpoints.

## 9. API Testing

The following tools and methods can be used to test the APIs:

- Postman for sending API requests.
- FastAPI Swagger UI for API exploration.
- JSON responses for checking returned data.
- Input validation testing.
- Error handling and authentication testing.

## 10. Future Improvements

- Add authentication and user-management APIs.
- Integrate real-time weather information.
- Connect agricultural market-price data sources.
- Improve API response time.
- Add multilingual response support.
- Integrate IoT sensor data.

## 11. Conclusion

This document provides an initial API documentation structure for KrishiSathi AI. It describes the proposed communication between the frontend and backend and outlines the expected inputs and outputs of different agricultural modules.

The endpoints and response formats will be updated according to the actual backend implementation.
