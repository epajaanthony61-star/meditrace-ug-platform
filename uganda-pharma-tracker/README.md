# Uganda Pharma Tracker - Backend

A mobile application backend for verified drug distribution across Uganda. This system allows patients to scan drug barcodes/QR codes or enter batch numbers to verify authenticity against National Drug Authority (NDA) records, and search nearby clinics/pharmacies for essential medicines with price comparisons in UGX.

## Features

### 1. Drug Verification
- **QR Code Scanning**: Verify drug authenticity by scanning QR codes on packaging
- **Batch Number Lookup**: Enter batch numbers manually for verification
- **NDA Integration**: Cross-reference with National Drug Authority records
- **Status Codes**: 
  - AUTHENTIC: Verified genuine product
  - COUNTERFEIT: Fake or unapproved product
  - EXPIRED: Product past expiry date
  - RECALLED: Product has been recalled
  - NOT_FOUND: No record in NDA database

### 2. Inventory Search & Optimization
- **Location-Based Search**: Find medicines near user's GPS coordinates
- **Price Comparison**: Compare prices across multiple facilities in UGX
- **Real-time Stock Levels**: Check availability before visiting
- **Facility Types**: Pharmacies, Clinics, Hospitals, Health Centers
- **Distance Calculation**: Haversine formula for accurate distance computation

### 3. Performance Optimizations
- **Query Caching**: 5-minute TTL cache for frequent searches
- **Spatial Indexing**: Efficient location-based queries
- **Batch Operations**: Bulk inventory updates supported
- **Low Stock Alerts**: Automated notifications for inventory management

## Project Structure

```
uganda-pharma-tracker/
└── backend/
    └── drug_tracker.py      # Main backend logic module
```

## Core Classes

### `NDADatabase`
Simulated National Drug Authority database interface that:
- Stores drug registration records
- Generates secure QR code hashes
- Verifies drugs by batch number or QR hash
- Tracks expiry dates and recall status

### `InventoryOptimizer`
Optimized inventory query system featuring:
- Facility management across Uganda districts
- Real-time inventory tracking
- Haversine distance calculations
- Query result caching
- Price comparison analytics
- Low stock alert generation

### `DrugVerificationService`
Unified API service combining:
- Drug verification endpoints
- Medicine search functionality
- Price comparison tools
- System statistics

## Usage Examples

### Initialize the Service
```python
from drug_tracker import DrugVerificationService

service = DrugVerificationService()
```

### Verify Drug by Batch Number
```python
result = service.verify_drug("NDA-2024-001", "batch")
print(result)
# Output: {
#   "success": true,
#   "status": "AUTHENTIC",
#   "drug_details": {...}
# }
```

### Verify Drug by QR Code
```python
qr_hash = "abc123..."  # Scanned from QR code
result = service.verify_drug("NDA-2024-001", "qr", qr_hash=qr_hash)
```

### Find Medicine Nearby
```python
# Kampala coordinates
results = service.find_medicine(
    product_name="Paracetamol",
    user_latitude=0.3476,
    user_longitude=32.5825,
    radius_km=50.0
)
```

### Compare Prices
```python
comparison = service.compare_prices("Amoxicillin 250mg", district="Kampala")
print(comparison["statistics"])
# Output: {
#   "min_price_ugx": 15000.0,
#   "max_price_ugx": 16000.0,
#   "avg_price_ugx": 15500.0
# }
```

### Get Low Stock Alerts
```python
alerts = service.inventory_optimizer.get_low_stock_alerts(threshold=20)
```

## API Response Formats

### Drug Verification Response
```json
{
  "success": true,
  "status": "AUTHENTIC",
  "batch_number": "NDA-2024-001",
  "verified_at": "2024-01-15T10:30:00",
  "drug_details": {
    "product_name": "Paracetamol 500mg",
    "manufacturer": "Quality Pharmaceuticals Ltd",
    "registration_number": "REG-UG-2023-0045",
    "expiry_date": "2026-01-14",
    "nda_approved": true
  }
}
```

### Medicine Search Response
```json
{
  "success": true,
  "product_name": "Paracetamol",
  "total_results": 3,
  "best_option": {
    "facility_name": "Kampala Central Pharmacy",
    "distance_km": 0.5,
    "price_ugx": 5000.0,
    "address": "Plot 12, Kampala Road",
    "contact_phone": "+256-414-123456"
  },
  "results": [...]
}
```

## Sample Data Included

The system comes pre-loaded with:
- **5 Facilities**: Across Kampala, Entebbe, Gulu, and Mbarara
- **3 Drug Products**: Paracetamol, Amoxicillin, Artemether-Lumefantrine
- **7 Inventory Items**: With varying quantities and prices

## Running the Demo

Execute the module directly to see a full demonstration:

```bash
cd backend
python drug_tracker.py
```

This will run through:
1. Drug verification by batch number
2. Drug verification by QR code
3. Medicine search near Kampala
4. Price comparison analysis
5. Low stock alerts
6. System statistics

## Future Enhancements

- **Production Database**: Replace simulated data with PostgreSQL/MongoDB
- **REST API**: Add Flask/FastAPI endpoints for mobile app integration
- **Authentication**: User and facility authentication system
- **Push Notifications**: Real-time alerts for recalls and low stock
- **Analytics Dashboard**: Usage statistics and trend analysis
- **Multi-language Support**: English, Swahili, Luganda
- **Offline Mode**: Local caching for areas with poor connectivity

## License

Uganda Pharma Tracker - Supporting safe medicine distribution across Uganda.
