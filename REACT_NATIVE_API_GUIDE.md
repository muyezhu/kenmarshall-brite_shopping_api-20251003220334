# React Native Mobile App API Integration Guide

## Overview
This guide provides comprehensive documentation for integrating the Brite Shopping API with a React Native mobile application. The API is designed to handle product management with store location data from Google Places, ensuring no duplicate data is stored.

## Base URL
```
http://your-api-domain.com
```

## Authentication
*Note: Authentication implementation pending. All endpoints currently public.*

---

## Core Workflow for Adding Products

### Step 1: Store Selection Flow

#### 1.1 Autocomplete Store Search
As the user types a store name, use the autocomplete endpoint for real-time suggestions:

**Endpoint:** `GET /stores/autocomplete`

**Query Parameters:**
- `input` (required): Partial text string the user is typing
- `location` (optional): User's current location as "latitude,longitude" 
- `radius` (optional): Search radius in meters (default: 50000)
- `session_token` (optional): Session token for billing optimization

**Example Request:**
```javascript
// React Native example
const searchStores = async (searchText, userLocation) => {
  const params = new URLSearchParams({
    input: searchText,
    location: userLocation ? `${userLocation.lat},${userLocation.lng}` : undefined,
    radius: 10000
  });
  
  const response = await fetch(`${API_BASE}/stores/autocomplete?${params}`);
  const data = await response.json();
  return data.suggestions;
};
```

**Response:**
```json
{
  "suggestions": [
    {
      "place_id": "ChIJN1t_tDeuEmsRUsoyG83frY4",
      "name": "Walmart Supercenter",
      "description": "Walmart Supercenter, 123 Main St, Kingston, Jamaica",
      "secondary_text": "123 Main St, Kingston"
    },
    // ... more suggestions
  ]
}
```

#### 1.2 Get Place Details
After user selects a store from autocomplete, fetch complete details:

**Endpoint:** `GET /places/details`

**Query Parameters:**
- `place_id` (required): Google Places ID from autocomplete selection

**Example Request:**
```javascript
const getStoreDetails = async (placeId) => {
  const response = await fetch(`${API_BASE}/places/details?place_id=${placeId}`);
  const data = await response.json();
  return data;
};
```

**Response:**
```json
{
  "place_details": {
    "place_id": "ChIJN1t_tDeuEmsRUsoyG83frY4",
    "name": "Walmart Supercenter",
    "address": "123 Main St, Kingston, Jamaica",
    "latitude": 18.0179,
    "longitude": -76.8099,
    "phone": "+1 876-555-0100"
  },
  "existing_store": null,  // or store object if already in database
  "is_new_store": true
}
```

### Step 2: Product Validation (Optional)

Before creating a product, check if it already exists:

**Endpoint:** `GET /products/check`

**Query Parameters:**
- `name` (required if no barcode): Product name
- `barcode` (optional): Product barcode for more accurate matching

**Example Request:**
```javascript
const checkProductExists = async (productName, barcode) => {
  const params = new URLSearchParams({
    name: productName,
    ...(barcode && { barcode })
  });
  
  const response = await fetch(`${API_BASE}/products/check?${params}`);
  const data = await response.json();
  return data;
};
```

**Response:**
```json
{
  "exists": false,
  "product": null,
  "message": "Product does not exist"
}
```

Or if product exists:
```json
{
  "exists": true,
  "product": {
    "_id": "507f1f77bcf86cd799439011",
    "name": "Coca Cola 500ml",
    "barcode": "1234567890",
    "description": "Refreshing soft drink"
  },
  "message": "Product already exists"
}
```

### Step 3: Create/Update Product with Price

**Endpoint:** `POST /products`

**Request Body:**
```json
{
  "product_data": {
    "name": "Coca Cola 500ml",           // Required
    "description": "Refreshing beverage", // Optional
    "barcode": "1234567890",              // Optional but recommended
    "category": "Beverages",              // Optional
    "brand": "Coca-Cola",                 // Optional
    "size": "500ml",                      // Optional
    "unit": "bottle"                      // Optional
  },
  "store_info": {
    "place_id": "ChIJN1t_tDeuEmsRUsoyG83frY4",  // Required
    "name": "Walmart Supercenter",                // Required
    "address": "123 Main St, Kingston",           // Recommended
    "latitude": 18.0179,                          // Optional
    "longitude": -76.8099                         // Optional
  },
  "price": 150.00,                      // Required
  "currency": "JMD",                    // Optional (default: "JMD")
  "check_duplicate": true                // Optional (default: true)
}
```

**Example Request:**
```javascript
const addProduct = async (productData, storeInfo, price) => {
  const response = await fetch(`${API_BASE}/products`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      product_data: productData,
      store_info: storeInfo,
      price: price,
      currency: 'JMD'
    })
  });
  
  const data = await response.json();
  return data;
};
```

**Response (New Product):**
```json
{
  "message": "Product created successfully",
  "product_id": "507f1f77bcf86cd799439011",
  "store_id": "507f191e810c19729de860ea",
  "price_id": "607f191e810c19729de860eb",
  "is_new_product": true,
  "is_new_price": true
}
```

**Response (Existing Product, New Price):**
```json
{
  "message": "Product already exists, new price added",
  "product_id": "507f1f77bcf86cd799439011",
  "store_id": "507f191e810c19729de860ea",
  "price_id": "607f191e810c19729de860eb",
  "is_new_product": false,
  "is_new_price": true
}
```

---

## Complete React Native Implementation Example

```javascript
// StoreSelector.js
import React, { useState, useCallback } from 'react';
import { View, TextInput, FlatList, TouchableOpacity, Text } from 'react-native';
import debounce from 'lodash.debounce';

const StoreSelector = ({ onStoreSelected, userLocation }) => {
  const [searchText, setSearchText] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);

  // Debounced search function
  const searchStores = useCallback(
    debounce(async (text) => {
      if (text.length < 2) {
        setSuggestions([]);
        return;
      }

      setLoading(true);
      try {
        const params = new URLSearchParams({
          input: text,
          ...(userLocation && {
            location: `${userLocation.latitude},${userLocation.longitude}`
          }),
          radius: 10000
        });

        const response = await fetch(
          `${API_BASE}/stores/autocomplete?${params}`
        );
        const data = await response.json();
        setSuggestions(data.suggestions || []);
      } catch (error) {
        console.error('Store search error:', error);
        setSuggestions([]);
      } finally {
        setLoading(false);
      }
    }, 300),
    [userLocation]
  );

  const handleTextChange = (text) => {
    setSearchText(text);
    searchStores(text);
  };

  const handleStoreSelect = async (suggestion) => {
    try {
      // Get full store details
      const response = await fetch(
        `${API_BASE}/places/details?place_id=${suggestion.place_id}`
      );
      const data = await response.json();
      
      // Pass complete store info to parent
      onStoreSelected({
        place_id: suggestion.place_id,
        name: data.place_details.name,
        address: data.place_details.address,
        latitude: data.place_details.latitude,
        longitude: data.place_details.longitude,
        is_new: data.is_new_store
      });
      
      // Clear search
      setSearchText('');
      setSuggestions([]);
    } catch (error) {
      console.error('Error fetching store details:', error);
    }
  };

  return (
    <View>
      <TextInput
        value={searchText}
        onChangeText={handleTextChange}
        placeholder="Search for store..."
        style={styles.input}
      />
      
      {loading && <Text>Searching...</Text>}
      
      <FlatList
        data={suggestions}
        keyExtractor={(item) => item.place_id}
        renderItem={({ item }) => (
          <TouchableOpacity
            onPress={() => handleStoreSelect(item)}
            style={styles.suggestion}
          >
            <Text style={styles.storeName}>{item.name}</Text>
            <Text style={styles.storeAddress}>{item.secondary_text}</Text>
          </TouchableOpacity>
        )}
      />
    </View>
  );
};

// AddProductScreen.js
import React, { useState } from 'react';
import { View, TextInput, Button, Alert, ScrollView } from 'react-native';
import StoreSelector from './StoreSelector';

const AddProductScreen = ({ navigation }) => {
  const [productName, setProductName] = useState('');
  const [description, setDescription] = useState('');
  const [barcode, setBarcode] = useState('');
  const [price, setPrice] = useState('');
  const [selectedStore, setSelectedStore] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    // Validation
    if (!productName || !selectedStore || !price) {
      Alert.alert('Error', 'Please fill in all required fields');
      return;
    }

    setLoading(true);

    try {
      // Optional: Check if product exists
      const checkResponse = await fetch(
        `${API_BASE}/products/check?name=${encodeURIComponent(productName)}` +
        (barcode ? `&barcode=${barcode}` : '')
      );
      const checkData = await checkResponse.json();

      if (checkData.exists) {
        // Ask user if they want to add price to existing product
        Alert.alert(
          'Product Exists',
          `"${checkData.product.name}" already exists. Add new price at this store?`,
          [
            { text: 'Cancel', style: 'cancel' },
            { text: 'Add Price', onPress: () => submitProduct(true) }
          ]
        );
      } else {
        submitProduct(false);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to check product: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const submitProduct = async (isExisting) => {
    setLoading(true);

    try {
      const payload = {
        product_data: {
          name: productName,
          description: description,
          ...(barcode && { barcode })
        },
        store_info: selectedStore,
        price: parseFloat(price),
        currency: 'JMD'
      };

      const response = await fetch(`${API_BASE}/products`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (response.ok) {
        Alert.alert(
          'Success',
          data.message,
          [
            {
              text: 'OK',
              onPress: () => navigation.goBack()
            }
          ]
        );
      } else {
        Alert.alert('Error', data.message || 'Failed to add product');
      }
    } catch (error) {
      Alert.alert('Error', 'Network error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container}>
      <TextInput
        value={productName}
        onChangeText={setProductName}
        placeholder="Product Name *"
        style={styles.input}
      />
      
      <TextInput
        value={description}
        onChangeText={setDescription}
        placeholder="Description (optional)"
        style={styles.input}
        multiline
      />
      
      <TextInput
        value={barcode}
        onChangeText={setBarcode}
        placeholder="Barcode (optional)"
        style={styles.input}
      />
      
      <StoreSelector
        onStoreSelected={setSelectedStore}
        userLocation={userLocation}
      />
      
      {selectedStore && (
        <View style={styles.selectedStore}>
          <Text>Selected: {selectedStore.name}</Text>
          <Text>{selectedStore.address}</Text>
        </View>
      )}
      
      <TextInput
        value={price}
        onChangeText={setPrice}
        placeholder="Price *"
        style={styles.input}
        keyboardType="numeric"
      />
      
      <Button
        title="Add Product"
        onPress={handleSubmit}
        disabled={loading}
      />
    </ScrollView>
  );
};
```

---

## Error Handling

### Common Error Responses

#### 400 Bad Request
```json
{
  "message": "Specific validation error message"
}
```

Common causes:
- Missing required fields
- Invalid data types
- Malformed request body

#### 404 Not Found
```json
{
  "message": "Resource not found"
}
```

#### 500 Internal Server Error
```json
{
  "message": "An error occurred"
}
```

#### 503 Service Unavailable
```json
{
  "message": "Google Maps service unavailable"
}
```

### React Native Error Handling Pattern

```javascript
const apiCall = async (url, options = {}) => {
  try {
    const response = await fetch(url, options);
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.message || `HTTP ${response.status}`);
    }
    
    return data;
  } catch (error) {
    // Network error or JSON parsing error
    if (!error.message) {
      throw new Error('Network error. Please check your connection.');
    }
    throw error;
  }
};
```

---

## Best Practices

### 1. Session Management for Autocomplete
Use session tokens to group autocomplete requests for billing optimization:

```javascript
import uuid from 'react-native-uuid';

class StoreSearchSession {
  constructor() {
    this.sessionToken = null;
  }
  
  startSession() {
    this.sessionToken = uuid.v4();
  }
  
  endSession() {
    this.sessionToken = null;
  }
  
  getToken() {
    return this.sessionToken;
  }
}
```

### 2. Caching Store Data
Cache frequently used stores to reduce API calls:

```javascript
import AsyncStorage from '@react-native-async-storage/async-storage';

const STORE_CACHE_KEY = 'cached_stores';
const CACHE_DURATION = 7 * 24 * 60 * 60 * 1000; // 7 days

const cacheStore = async (storeData) => {
  try {
    const cache = await AsyncStorage.getItem(STORE_CACHE_KEY);
    const stores = cache ? JSON.parse(cache) : {};
    
    stores[storeData.place_id] = {
      ...storeData,
      cached_at: Date.now()
    };
    
    await AsyncStorage.setItem(STORE_CACHE_KEY, JSON.stringify(stores));
  } catch (error) {
    console.error('Cache error:', error);
  }
};

const getCachedStore = async (placeId) => {
  try {
    const cache = await AsyncStorage.getItem(STORE_CACHE_KEY);
    if (!cache) return null;
    
    const stores = JSON.parse(cache);
    const store = stores[placeId];
    
    if (store && Date.now() - store.cached_at < CACHE_DURATION) {
      return store;
    }
    
    return null;
  } catch (error) {
    console.error('Cache retrieval error:', error);
    return null;
  }
};
```

### 3. Barcode Scanning Integration
Integrate barcode scanning for accurate product identification:

```javascript
import { RNCamera } from 'react-native-camera';

const BarcodeScannerScreen = ({ onBarcodeScanned }) => {
  const handleBarcode = ({ data }) => {
    onBarcodeScanned(data);
  };
  
  return (
    <RNCamera
      style={styles.camera}
      onBarCodeRead={handleBarcode}
      barCodeTypes={[RNCamera.Constants.BarCodeType.ean13]}
    />
  );
};
```

### 4. Location Services
Request and use user location for better store suggestions:

```javascript
import Geolocation from '@react-native-community/geolocation';

const getCurrentLocation = () => {
  return new Promise((resolve, reject) => {
    Geolocation.getCurrentPosition(
      (position) => {
        resolve({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude
        });
      },
      (error) => reject(error),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 10000 }
    );
  });
};
```

### 5. Offline Support
Queue operations when offline:

```javascript
import NetInfo from '@react-native-community/netinfo';
import AsyncStorage from '@react-native-async-storage/async-storage';

const OFFLINE_QUEUE_KEY = 'offline_product_queue';

const queueOfflineProduct = async (productData) => {
  const queue = await AsyncStorage.getItem(OFFLINE_QUEUE_KEY);
  const items = queue ? JSON.parse(queue) : [];
  
  items.push({
    ...productData,
    queued_at: Date.now(),
    id: uuid.v4()
  });
  
  await AsyncStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(items));
};

const syncOfflineQueue = async () => {
  const state = await NetInfo.fetch();
  if (!state.isConnected) return;
  
  const queue = await AsyncStorage.getItem(OFFLINE_QUEUE_KEY);
  if (!queue) return;
  
  const items = JSON.parse(queue);
  const failed = [];
  
  for (const item of items) {
    try {
      await addProduct(item);
    } catch (error) {
      failed.push(item);
    }
  }
  
  if (failed.length > 0) {
    await AsyncStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(failed));
  } else {
    await AsyncStorage.removeItem(OFFLINE_QUEUE_KEY);
  }
};
```

---

## Testing Endpoints with cURL

### Test Store Autocomplete
```bash
curl -X GET "http://localhost:5000/stores/autocomplete?input=walmart&location=18.0179,-76.8099"
```

### Test Product Check
```bash
curl -X GET "http://localhost:5000/products/check?name=Coca%20Cola&barcode=1234567890"
```

### Test Product Creation
```bash
curl -X POST "http://localhost:5000/products" \
  -H "Content-Type: application/json" \
  -d '{
    "product_data": {
      "name": "Test Product",
      "description": "Test Description",
      "barcode": "1234567890"
    },
    "store_info": {
      "place_id": "ChIJN1t_tDeuEmsRUsoyG83frY4",
      "name": "Test Store",
      "address": "123 Test St"
    },
    "price": 99.99,
    "currency": "JMD"
  }'
```

---

## API Rate Limits and Quotas

### Google Places API Limits
- Autocomplete: 100,000 requests per month free
- Place Details: 100,000 requests per month free
- Session tokens help group autocomplete requests

### Recommendations
1. Implement client-side debouncing (300-500ms)
2. Cache place details for 7 days
3. Use session tokens for autocomplete sequences
4. Implement exponential backoff for retries

---

## Migration and Updates

### Database Indexes
Ensure MongoDB has proper indexes for performance:

```javascript
// Products collection
db.products.createIndex({ "name": 1 });
db.products.createIndex({ "barcode": 1 });
db.products.createIndex({ "name": "text" });

// Stores collection
db.stores.createIndex({ "place_id": 1 }, { unique: true });
db.stores.createIndex({ "store": 1 });

// Product prices collection
db.product_prices.createIndex({ "product_id": 1, "store_id": 1 }, { unique: true });
db.product_prices.createIndex({ "product_id": 1 });
db.product_prices.createIndex({ "store_id": 1 });
```

---

## Support and Troubleshooting

### Common Issues

1. **Duplicate Products Created**
   - Ensure `check_duplicate` is true (default)
   - Use barcode when available for accurate matching
   - Implement client-side validation

2. **Store Not Found**
   - Verify Google Maps API key is valid
   - Check if place_id is current (they can change)
   - Ensure proper network connectivity

3. **Price Not Updating**
   - System automatically updates existing price for product-store combination
   - Check response to verify if price was updated or created

4. **Slow Autocomplete**
   - Implement debouncing (300-500ms recommended)
   - Use location parameter to bias results
   - Consider caching recent searches

---

## Version History

### v1.0.0 (Current)
- Store selection via Google Places Autocomplete
- Product duplicate prevention
- Store duplicate prevention via place_id
- Price duplicate prevention
- Product existence checking
- Place details endpoint

### Planned Features (v2.0.0)
- User authentication and authorization
- Product image upload
- Price history tracking
- Store operating hours
- Product categories and filtering
- Bulk product import
- Push notifications for price changes