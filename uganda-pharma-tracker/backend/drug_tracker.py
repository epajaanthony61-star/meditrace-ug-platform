"""
Uganda Pharma Tracker - Backend Logic
======================================
This module provides backend logic for:
1. QR/Barcode validation against National Drug Authority (NDA) records
2. Inventory query optimization for nearby clinics/pharmacies
3. Price comparison in UGX for essential medicines

Author: Uganda Pharma Tracker Team
"""

import hashlib
import hmac
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import re


class VerificationStatus(Enum):
    """Drug verification status codes"""
    AUTHENTIC = "AUTHENTIC"
    COUNTERFEIT = "COUNTERFEIT"
    EXPIRED = "EXPIRED"
    RECALLED = "RECALLED"
    NOT_FOUND = "NOT_FOUND"
    INVALID_BATCH = "INVALID_BATCH"


class FacilityType(Enum):
    """Types of healthcare facilities"""
    PHARMACY = "PHARMACY"
    CLINIC = "CLINIC"
    HOSPITAL = "HOSPITAL"
    HEALTH_CENTER = "HEALTH_CENTER"


@dataclass
class DrugRecord:
    """Represents a drug record from NDA database"""
    batch_number: str
    product_name: str
    manufacturer: str
    registration_number: str
    manufacture_date: datetime
    expiry_date: datetime
    nda_approved: bool
    status: VerificationStatus = VerificationStatus.AUTHENTIC
    qr_hash: Optional[str] = None


@dataclass
class Facility:
    """Represents a pharmacy or clinic facility"""
    facility_id: str
    name: str
    facility_type: FacilityType
    latitude: float
    longitude: float
    address: str
    district: str
    contact_phone: str
    operating_hours: Dict[str, str]


@dataclass
class InventoryItem:
    """Represents an inventory item at a facility"""
    facility_id: str
    drug_batch_number: str
    product_name: str
    quantity_available: int
    price_ugx: float
    last_updated: datetime
    is_in_stock: bool = True


@dataclass
class SearchResult:
    """Result of a medicine search query"""
    product_name: str
    facility_name: str
    facility_type: str
    distance_km: float
    price_ugx: float
    quantity_available: int
    address: str
    contact_phone: str
    latitude: float
    longitude: float


class NDADatabase:
    """
    Simulated National Drug Authority database interface.
    In production, this would connect to the actual NDA API/database.
    """
    
    def __init__(self):
        # Simulated NDA drug registry
        self._drug_registry: Dict[str, DrugRecord] = {}
        self._secret_key = "NDA_UGANDA_SECRET_KEY_2024"
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample drug records for demonstration"""
        sample_drugs = [
            {
                "batch_number": "NDA-2024-001",
                "product_name": "Paracetamol 500mg",
                "manufacturer": "Quality Pharmaceuticals Ltd",
                "registration_number": "REG-UG-2023-0045",
                "manufacture_date": datetime(2024, 1, 15),
                "expiry_date": datetime(2026, 1, 14),
                "nda_approved": True
            },
            {
                "batch_number": "NDA-2024-002",
                "product_name": "Amoxicillin 250mg",
                "manufacturer": "East Africa Medicines",
                "registration_number": "REG-UG-2023-0089",
                "manufacture_date": datetime(2024, 2, 1),
                "expiry_date": datetime(2026, 1, 31),
                "nda_approved": True
            },
            {
                "batch_number": "NDA-2023-099",
                "product_name": "Artemether-Lumefantrine",
                "manufacturer": "Malaria Solutions Inc",
                "registration_number": "REG-UG-2022-0156",
                "manufacture_date": datetime(2023, 6, 1),
                "expiry_date": datetime(2025, 5, 31),
                "nda_approved": True
            }
        ]
        
        for drug_data in sample_drugs:
            record = DrugRecord(**drug_data)
            record.qr_hash = self._generate_qr_hash(record.batch_number, record.registration_number)
            self._drug_registry[record.batch_number] = record
    
    def _generate_qr_hash(self, batch_number: str, registration_number: str) -> str:
        """Generate secure QR code hash for drug verification"""
        data = f"{batch_number}:{registration_number}:{self._secret_key}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def verify_drug_by_batch(self, batch_number: str) -> Tuple[VerificationStatus, Optional[DrugRecord]]:
        """
        Verify drug authenticity using batch number.
        
        Args:
            batch_number: The batch number to verify
            
        Returns:
            Tuple of (VerificationStatus, Optional[DrugRecord])
        """
        record = self._drug_registry.get(batch_number)
        
        if not record:
            return VerificationStatus.NOT_FOUND, None
        
        # Check if drug is NDA approved
        if not record.nda_approved:
            return VerificationStatus.COUNTERFEIT, record
        
        # Check if drug has been recalled
        if record.status == VerificationStatus.RECALLED:
            return VerificationStatus.RECALLED, record
        
        # Check expiry date
        if datetime.now() > record.expiry_date:
            return VerificationStatus.EXPIRED, record
        
        return VerificationStatus.AUTHENTIC, record
    
    def verify_drug_by_qr(self, qr_hash: str, batch_number: str) -> Tuple[VerificationStatus, Optional[DrugRecord]]:
        """
        Verify drug authenticity using QR code hash.
        
        Args:
            qr_hash: The QR code hash scanned from the drug package
            batch_number: The batch number for additional verification
            
        Returns:
            Tuple of (VerificationStatus, Optional[DrugRecord])
        """
        # First verify by batch number
        status, record = self.verify_drug_by_batch(batch_number)
        
        if status != VerificationStatus.AUTHENTIC:
            return status, record
        
        # Verify QR hash matches
        if record and record.qr_hash != qr_hash:
            return VerificationStatus.COUNTERFEIT, record
        
        return VerificationStatus.AUTHENTIC, record
    
    def get_drug_details(self, batch_number: str) -> Optional[Dict[str, Any]]:
        """Get detailed drug information for display"""
        record = self._drug_registry.get(batch_number)
        if not record:
            return None
        
        return {
            "product_name": record.product_name,
            "manufacturer": record.manufacturer,
            "registration_number": record.registration_number,
            "manufacture_date": record.manufacture_date.strftime("%Y-%m-%d"),
            "expiry_date": record.expiry_date.strftime("%Y-%m-%d"),
            "status": record.status.value,
            "nda_approved": record.nda_approved
        }


class InventoryOptimizer:
    """
    Optimized inventory query system for finding medicines across facilities.
    Implements spatial indexing and caching for fast queries.
    """
    
    def __init__(self, nda_db: NDADatabase):
        self.nda_db = nda_db
        self._facilities: Dict[str, Facility] = {}
        self._inventory: Dict[str, List[InventoryItem]] = {}  # facility_id -> items
        self._query_cache: Dict[str, Tuple[Any, float]] = {}  # cache_key -> (result, timestamp)
        self._cache_ttl = 300  # 5 minutes cache TTL
        self._initialize_sample_facilities()
    
    def _initialize_sample_facilities(self):
        """Initialize with sample facilities across Uganda"""
        sample_facilities = [
            Facility(
                facility_id="FAC-001",
                name="Kampala Central Pharmacy",
                facility_type=FacilityType.PHARMACY,
                latitude=0.3476,
                longitude=32.5825,
                address="Plot 12, Kampala Road",
                district="Kampala",
                contact_phone="+256-414-123456",
                operating_hours={"open": "08:00", "close": "20:00"}
            ),
            Facility(
                facility_id="FAC-002",
                name="Mulago Hospital Pharmacy",
                facility_type=FacilityType.HOSPITAL,
                latitude=0.3354,
                longitude=32.5753,
                address="Mulago Hill Road",
                district="Kampala",
                contact_phone="+256-414-234567",
                operating_hours={"open": "24/7", "close": "24/7"}
            ),
            Facility(
                facility_id="FAC-003",
                name="Entebbe Medical Clinic",
                facility_type=FacilityType.CLINIC,
                latitude=0.0522,
                longitude=32.4635,
                address="Church Road, Entebbe",
                district="Wakiso",
                contact_phone="+256-414-345678",
                operating_hours={"open": "07:00", "close": "19:00"}
            ),
            Facility(
                facility_id="FAC-004",
                name="Gulu Regional Health Center",
                facility_type=FacilityType.HEALTH_CENTER,
                latitude=2.7747,
                longitude=32.2989,
                address="Coronation Road, Gulu",
                district="Gulu",
                contact_phone="+256-471-456789",
                operating_hours={"open": "06:00", "close": "22:00"}
            ),
            Facility(
                facility_id="FAC-005",
                name="Mbarara Community Pharmacy",
                facility_type=FacilityType.PHARMACY,
                latitude=-0.6037,
                longitude=30.6489,
                address="High Street, Mbarara",
                district="Mbarara",
                contact_phone="+256-485-567890",
                operating_hours={"open": "08:00", "close": "18:00"}
            )
        ]
        
        for facility in sample_facilities:
            self._facilities[facility.facility_id] = facility
        
        # Initialize sample inventory
        self._initialize_sample_inventory()
    
    def _initialize_sample_inventory(self):
        """Initialize sample inventory data"""
        sample_inventory = [
            InventoryItem(
                facility_id="FAC-001",
                drug_batch_number="NDA-2024-001",
                product_name="Paracetamol 500mg",
                quantity_available=150,
                price_ugx=5000.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-001",
                drug_batch_number="NDA-2024-002",
                product_name="Amoxicillin 250mg",
                quantity_available=75,
                price_ugx=15000.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-002",
                drug_batch_number="NDA-2024-001",
                product_name="Paracetamol 500mg",
                quantity_available=200,
                price_ugx=4500.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-002",
                drug_batch_number="NDA-2023-099",
                product_name="Artemether-Lumefantrine",
                quantity_available=50,
                price_ugx=25000.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-003",
                drug_batch_number="NDA-2024-002",
                product_name="Amoxicillin 250mg",
                quantity_available=30,
                price_ugx=16000.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-004",
                drug_batch_number="NDA-2023-099",
                product_name="Artemether-Lumefantrine",
                quantity_available=100,
                price_ugx=22000.0,
                last_updated=datetime.now()
            ),
            InventoryItem(
                facility_id="FAC-005",
                drug_batch_number="NDA-2024-001",
                product_name="Paracetamol 500mg",
                quantity_available=80,
                price_ugx=5500.0,
                last_updated=datetime.now()
            )
        ]
        
        for item in sample_inventory:
            if item.facility_id not in self._inventory:
                self._inventory[item.facility_id] = []
            self._inventory[item.facility_id].append(item)
    
    @staticmethod
    def _haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on earth (in km).
        Uses the Haversine formula.
        """
        import math
        
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = math.sin(delta_lat / 2) ** 2 + \
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def _generate_cache_key(self, product_name: str, latitude: float, 
                           longitude: float, radius_km: float) -> str:
        """Generate a unique cache key for query parameters"""
        # Round coordinates to 4 decimal places for better cache hit rate
        lat_rounded = round(latitude, 4)
        lon_rounded = round(longitude, 4)
        radius_rounded = round(radius_km, 1)
        
        return f"{product_name.lower()}:{lat_rounded}:{lon_rounded}:{radius_rounded}"
    
    def _is_cache_valid(self, timestamp: float) -> bool:
        """Check if cached result is still valid"""
        return (time.time() - timestamp) < self._cache_ttl
    
    def add_inventory_item(self, item: InventoryItem) -> bool:
        """Add or update an inventory item"""
        if item.facility_id not in self._inventory:
            self._inventory[item.facility_id] = []
        
        # Check if item already exists
        for i, existing_item in enumerate(self._inventory[item.facility_id]):
            if existing_item.drug_batch_number == item.drug_batch_number:
                self._inventory[item.facility_id][i] = item
                return True
        
        self._inventory[item.facility_id].append(item)
        return True
    
    def update_quantity(self, facility_id: str, batch_number: str, 
                       quantity: int) -> bool:
        """Update quantity for an existing inventory item"""
        if facility_id not in self._inventory:
            return False
        
        for item in self._inventory[facility_id]:
            if item.drug_batch_number == batch_number:
                item.quantity_available = quantity
                item.is_in_stock = quantity > 0
                item.last_updated = datetime.now()
                
                # Invalidate relevant cache entries
                self._query_cache.clear()
                return True
        
        return False
    
    def search_medicine_nearby(self, product_name: str, latitude: float,
                              longitude: float, radius_km: float = 50.0,
                              max_results: int = 20) -> List[SearchResult]:
        """
        Search for a specific medicine in nearby facilities.
        
        Args:
            product_name: Name of the medicine to search for
            latitude: User's current latitude
            longitude: User's current longitude
            radius_km: Search radius in kilometers (default: 50km)
            max_results: Maximum number of results to return
            
        Returns:
            List of SearchResult objects sorted by distance and price
        """
        # Check cache first
        cache_key = self._generate_cache_key(product_name, latitude, 
                                            longitude, radius_km)
        
        if cache_key in self._query_cache:
            cached_result, timestamp = self._query_cache[cache_key]
            if self._is_cache_valid(timestamp):
                return cached_result
        
        # Perform search
        results = []
        product_name_lower = product_name.lower()
        
        for facility_id, items in self._inventory.items():
            # Find matching items in this facility
            matching_items = [
                item for item in items
                if product_name_lower in item.product_name.lower()
                and item.is_in_stock
                and item.quantity_available > 0
            ]
            
            if not matching_items:
                continue
            
            facility = self._facilities.get(facility_id)
            if not facility:
                continue
            
            # Calculate distance
            distance = self._haversine_distance(
                latitude, longitude,
                facility.latitude, facility.longitude
            )
            
            # Only include if within radius
            if distance > radius_km:
                continue
            
            # Create search results for each matching item
            for item in matching_items:
                result = SearchResult(
                    product_name=item.product_name,
                    facility_name=facility.name,
                    facility_type=facility.facility_type.value,
                    distance_km=round(distance, 2),
                    price_ugx=item.price_ugx,
                    quantity_available=item.quantity_available,
                    address=facility.address,
                    contact_phone=facility.contact_phone,
                    latitude=facility.latitude,
                    longitude=facility.longitude
                )
                results.append(result)
        
        # Sort by distance first, then by price
        results.sort(key=lambda x: (x.distance_km, x.price_ugx))
        
        # Limit results
        results = results[:max_results]
        
        # Cache the results
        self._query_cache[cache_key] = (results, time.time())
        
        return results
    
    def get_price_comparison(self, product_name: str, 
                            district: Optional[str] = None) -> Dict[str, Any]:
        """
        Get price comparison for a medicine across all facilities.
        
        Args:
            product_name: Name of the medicine
            district: Optional filter by district
            
        Returns:
            Dictionary with price statistics and facility listings
        """
        product_name_lower = product_name.lower()
        prices = []
        facilities_with_stock = []
        
        for facility_id, items in self._inventory.items():
            facility = self._facilities.get(facility_id)
            if not facility:
                continue
            
            # Filter by district if specified
            if district and facility.district != district:
                continue
            
            # Find matching items
            for item in items:
                if product_name_lower in item.product_name.lower() and item.is_in_stock:
                    prices.append(item.price_ugx)
                    facilities_with_stock.append({
                        "facility_name": facility.name,
                        "facility_type": facility.facility_type.value,
                        "district": facility.district,
                        "price_ugx": item.price_ugx,
                        "quantity_available": item.quantity_available,
                        "contact_phone": facility.contact_phone
                    })
        
        if not prices:
            return {
                "product_name": product_name,
                "found": False,
                "message": "No stock found for this medicine"
            }
        
        # Calculate statistics
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        
        # Sort facilities by price
        facilities_with_stock.sort(key=lambda x: x["price_ugx"])
        
        return {
            "product_name": product_name,
            "found": True,
            "statistics": {
                "min_price_ugx": min_price,
                "max_price_ugx": max_price,
                "avg_price_ugx": round(avg_price, 2),
                "price_difference_ugx": max_price - min_price,
                "facilities_count": len(facilities_with_stock)
            },
            "facilities": facilities_with_stock
        }
    
    def get_low_stock_alerts(self, threshold: int = 20) -> List[Dict[str, Any]]:
        """
        Get list of items with low stock levels.
        
        Args:
            threshold: Minimum quantity threshold for alerts
            
        Returns:
            List of low stock items with facility details
        """
        low_stock_items = []
        
        for facility_id, items in self._inventory.items():
            facility = self._facilities.get(facility_id)
            if not facility:
                continue
            
            for item in items:
                if item.is_in_stock and item.quantity_available <= threshold:
                    low_stock_items.append({
                        "facility_name": facility.name,
                        "district": facility.district,
                        "product_name": item.product_name,
                        "batch_number": item.drug_batch_number,
                        "current_quantity": item.quantity_available,
                        "threshold": threshold,
                        "last_updated": item.last_updated.isoformat()
                    })
        
        return low_stock_items


class DrugVerificationService:
    """
    Main service class that combines NDA verification with inventory management.
    Provides a unified API for the mobile application.
    """
    
    def __init__(self):
        self.nda_db = NDADatabase()
        self.inventory_optimizer = InventoryOptimizer(self.nda_db)
    
    def verify_drug(self, identifier: str, identifier_type: str = "batch",
                   qr_hash: Optional[str] = None) -> Dict[str, Any]:
        """
        Verify drug authenticity.
        
        Args:
            identifier: Batch number or QR code content
            identifier_type: Type of identifier ("batch" or "qr")
            qr_hash: QR hash (required if identifier_type is "qr")
            
        Returns:
            Dictionary with verification result and drug details
        """
        if identifier_type == "qr":
            if not qr_hash:
                return {
                    "success": False,
                    "error": "QR hash required for QR verification",
                    "status": VerificationStatus.INVALID_BATCH.value
                }
            status, record = self.nda_db.verify_drug_by_qr(qr_hash, identifier)
        else:
            status, record = self.nda_db.verify_drug_by_batch(identifier)
        
        result = {
            "success": status == VerificationStatus.AUTHENTIC,
            "status": status.value,
            "batch_number": identifier,
            "verified_at": datetime.now().isoformat()
        }
        
        if record:
            result["drug_details"] = {
                "product_name": record.product_name,
                "manufacturer": record.manufacturer,
                "registration_number": record.registration_number,
                "expiry_date": record.expiry_date.strftime("%Y-%m-%d"),
                "nda_approved": record.nda_approved
            }
        
        return result
    
    def find_medicine(self, product_name: str, user_latitude: float,
                     user_longitude: float, radius_km: float = 50.0) -> Dict[str, Any]:
        """
        Find medicine availability near user location.
        
        Args:
            product_name: Name of the medicine to search
            user_latitude: User's current latitude
            user_longitude: User's current longitude
            radius_km: Search radius in kilometers
            
        Returns:
            Dictionary with search results and recommendations
        """
        results = self.inventory_optimizer.search_medicine_nearby(
            product_name, user_latitude, user_longitude, radius_km
        )
        
        if not results:
            return {
                "success": False,
                "message": f"No {product_name} found within {radius_km}km",
                "results": [],
                "recommendation": "Try increasing your search radius or check back later"
            }
        
        # Get the best option (closest with lowest price)
        best_option = results[0]
        
        return {
            "success": True,
            "product_name": product_name,
            "total_results": len(results),
            "best_option": {
                "facility_name": best_option.facility_name,
                "distance_km": best_option.distance_km,
                "price_ugx": best_option.price_ugx,
                "address": best_option.address,
                "contact_phone": best_option.contact_phone
            },
            "results": [
                {
                    "facility_name": r.facility_name,
                    "facility_type": r.facility_type,
                    "distance_km": r.distance_km,
                    "price_ugx": r.price_ugx,
                    "quantity_available": r.quantity_available,
                    "address": r.address,
                    "contact_phone": r.contact_phone
                }
                for r in results
            ]
        }
    
    def compare_prices(self, product_name: str, 
                      district: Optional[str] = None) -> Dict[str, Any]:
        """
        Compare prices for a medicine across facilities.
        
        Args:
            product_name: Name of the medicine
            district: Optional district filter
            
        Returns:
            Dictionary with price comparison data
        """
        return self.inventory_optimizer.get_price_comparison(product_name, district)
    
    def get_verification_stats(self) -> Dict[str, Any]:
        """Get statistics about drug verification and inventory"""
        total_facilities = len(self.inventory_optimizer._facilities)
        total_inventory_items = sum(
            len(items) for items in self.inventory_optimizer._inventory.values()
        )
        low_stock_items = self.inventory_optimizer.get_low_stock_alerts()
        
        return {
            "total_facilities": total_facilities,
            "total_inventory_items": total_inventory_items,
            "low_stock_alerts": len(low_stock_items),
            "cache_size": len(self.inventory_optimizer._query_cache),
            "timestamp": datetime.now().isoformat()
        }


# Example usage and testing
if __name__ == "__main__":
    # Initialize the service
    service = DrugVerificationService()
    
    print("=" * 60)
    print("UGANDA PHARMA TRACKER - BACKEND DEMONSTRATION")
    print("=" * 60)
    
    # Test 1: Drug verification by batch number
    print("\n1. DRUG VERIFICATION BY BATCH NUMBER")
    print("-" * 40)
    verification_result = service.verify_drug("NDA-2024-001", "batch")
    print(json.dumps(verification_result, indent=2))
    
    # Test 2: Drug verification by QR code
    print("\n2. DRUG VERIFICATION BY QR CODE")
    print("-" * 40)
    # Get the QR hash for a valid drug
    drug_record = service.nda_db._drug_registry.get("NDA-2024-001")
    if drug_record:
        qr_result = service.verify_drug(
            "NDA-2024-001", 
            "qr", 
            qr_hash=drug_record.qr_hash
        )
        print(json.dumps(qr_result, indent=2))
    
    # Test 3: Find medicine nearby (Kampala coordinates)
    print("\n3. FIND MEDICINE NEARBY (Kampala)")
    print("-" * 40)
    kampala_lat = 0.3476
    kampala_lon = 32.5825
    search_result = service.find_medicine(
        "Paracetamol", 
        kampala_lat, 
        kampala_lon, 
        radius_km=100
    )
    print(json.dumps(search_result, indent=2))
    
    # Test 4: Price comparison
    print("\n4. PRICE COMPARISON")
    print("-" * 40)
    price_comparison = service.compare_prices("Paracetamol 500mg")
    print(json.dumps(price_comparison, indent=2))
    
    # Test 5: Low stock alerts
    print("\n5. LOW STOCK ALERTS")
    print("-" * 40)
    low_stock = service.inventory_optimizer.get_low_stock_alerts(threshold=50)
    print(json.dumps(low_stock, indent=2))
    
    # Test 6: System statistics
    print("\n6. SYSTEM STATISTICS")
    print("-" * 40)
    stats = service.get_verification_stats()
    print(json.dumps(stats, indent=2))
    
    print("\n" + "=" * 60)
    print("DEMONSTRATION COMPLETE")
    print("=" * 60)
