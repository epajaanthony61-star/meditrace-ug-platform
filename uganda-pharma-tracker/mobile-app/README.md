# Uganda Pharma Tracker - Mobile App

## Overview
A cross-platform mobile application built with Flet (Python) for verifying drug authenticity and finding medicines across Uganda.

## Features

### 🏠 Home Screen
- **Scan QR/Barcode**: Verify drug authenticity against NDA records
- **Search Medicine**: Find specific medicines with price comparisons
- **Nearby Pharmacies**: Locate healthcare facilities with stock information

### 🔍 Drug Verification
- Scan QR codes, barcodes, or enter batch numbers manually
- Real-time verification against National Drug Authority (NDA) database
- Display drug details: name, manufacturer, batch number, expiry date
- Status indicators: AUTHENTIC, COUNTERFEIT, EXPIRED, RECALLED
- Visual feedback with color-coded results (green for authentic, red for warnings)

### 💊 Medicine Search
- Search by medicine name
- Price comparison across multiple facilities in UGX
- Stock level indicators (High/Medium/Low)
- Distance from current location
- Facility type identification (Pharmacy/Clinic/Hospital)
- Direct navigation to facilities

### 📍 Nearby Facilities
- Location-based search using GPS
- List of pharmacies, clinics, and hospitals
- Distance calculations in kilometers
- Medicine inventory counts per facility
- Quick access to directions

## Installation

### Prerequisites
```bash
pip install flet
```

### Running the App
```bash
cd mobile-app
python app.py
```

The app will launch in your default browser as a web app, or you can run it as a desktop/mobile app.

## Usage Examples

### Testing Drug Verification
1. Navigate to "Scan QR/Barcode"
2. Enter test QR code: `QR123456789` (Authentic Paracetamol)
3. Or enter: `QR987654321` (Expired Amoxicillin)
4. View verification results with NDA approval status

### Testing Medicine Search
1. Navigate to "Search Medicine"
2. Enter: `Paracetamol`
3. View results sorted by price (lowest first)
4. See stock levels and distances for each facility

### Testing Nearby Facilities
1. Navigate to "Nearby Pharmacies"
2. View list of healthcare facilities around Kampala
3. See medicine counts and distances

## UI Design

### Color Scheme
- **Primary**: #1a5f7a (Deep Teal - NDA branding)
- **Success**: #2e8b57 (Sea Green - Authentic drugs)
- **Warning**: #ffa500 (Orange - Medium stock)
- **Danger**: #dc3545 (Red - Expired/Counterfeit)
- **Accent**: #ff6b35 (Coral - Action buttons)

### Typography
- Headers: Bold, 24-28px
- Body: Regular, 14-16px
- Prices: Bold, 18px with UGX currency

### Components
- Card-based layout with shadows
- Rounded corners (10-15px border radius)
- Icon-enhanced buttons
- Color-coded status indicators
- Responsive design for mobile screens

## Mock Data
The app includes sample data for testing:
- 2 drugs in verification database
- 3 inventory items with different prices
- 4 nearby facilities in Kampala area

## Integration with Backend
To connect with the actual backend (`drug_tracker.py`):
1. Replace `MockDrugService` with API calls to the backend
2. Use REST endpoints for verification and search
3. Implement real-time GPS location services
4. Add camera integration for QR scanning

## Future Enhancements
- Real camera QR scanner integration
- GPS location services
- User authentication and profiles
- Medicine availability alerts
- Prescription upload feature
- Multi-language support (English, Luganda, Swahili)
- Offline mode for rural areas
- Push notifications for recalls

## Screenshots Structure

### Screen 1: Home
```
┌─────────────────────────┐
│  🇺🇬 Pharma Tracker     │
├─────────────────────────┤
│                         │
│   🇺🇬 Uganda Pharma     │
│      Tracker            │
│   Verify & Find Meds    │
│                         │
│  ┌───────────────────┐  │
│  │ 📷 Scan QR Code   │  │
│  └───────────────────┘  │
│  ┌───────────────────┐  │
│  │ 🔍 Search Medicine│  │
│  └───────────────────┘  │
│  ┌───────────────────┐  │
│  │ 📍 Nearby Pharmacy│  │
│  └───────────────────┘  │
│                         │
└─────────────────────────┘
```

### Screen 2: Verification Result
```
┌─────────────────────────┐
│  Scan Drug              │
├─────────────────────────┤
│  [QR Code Input Field]  │
│  [Verify Button]        │
│                         │
│  ┌─────────────────┐    │
│  │ ✅ AUTHENTIC    │    │
│  │                 │    │
│  │ Paracetamol 500mg│   │
│  │ Manufacturer... │    │
│  │ Batch: BATCH001 │    │
│  │ Expiry: 2025-12 │    │
│  │ NDA Approved ✓  │    │
│  └─────────────────┘    │
└─────────────────────────┘
```

### Screen 3: Search Results
```
┌─────────────────────────┐
│  Search Medicine        │
├─────────────────────────┤
│  [Search Input]         │
│  [Search Button]        │
│                         │
│  Paracetamol 500mg      │
│  📍 City Clinic         │
│  4,500 UGX 📦 Medium    │
│  [Get Directions]       │
│  ─────────────────────  │
│  Paracetamol 500mg      │
│  📍 Kampala Pharmacy    │
│  5,000 UGX 📦 High      │
│  [Get Directions]       │
└─────────────────────────┘
```

## License
MIT License - Uganda Pharma Tracker Project
