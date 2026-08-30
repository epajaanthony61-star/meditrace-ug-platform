import flet as ft
from datetime import datetime, timedelta

# Mock backend service integration
class MockDrugService:
    def __init__(self):
        self.drugs = {
            "QR123456789": {
                "name": "Paracetamol 500mg",
                "manufacturer": "Quality Pharmaceuticals Ltd",
                "batch_number": "BATCH001",
                "expiry_date": "2025-12-31",
                "status": "AUTHENTIC",
                "nda_approved": True
            },
            "QR987654321": {
                "name": "Amoxicillin 250mg",
                "manufacturer": "MediCare Industries",
                "batch_number": "BATCH002",
                "expiry_date": "2024-06-30",
                "status": "EXPIRED",
                "nda_approved": False
            }
        }
        
        self.inventory = [
            {
                "facility_name": "Kampala Pharmacy",
                "facility_type": "Pharmacy",
                "location": {"lat": 0.3476, "lng": 32.5825},
                "medicine": "Paracetamol 500mg",
                "price_ugx": 5000,
                "stock_level": "High",
                "distance_km": 0.5
            },
            {
                "facility_name": "City Clinic",
                "facility_type": "Clinic",
                "location": {"lat": 0.3200, "lng": 32.5900},
                "medicine": "Paracetamol 500mg",
                "price_ugx": 4500,
                "stock_level": "Medium",
                "distance_km": 1.2
            },
            {
                "facility_name": "HealthPlus Hospital",
                "facility_type": "Hospital",
                "location": {"lat": 0.3600, "lng": 32.5700},
                "medicine": "Paracetamol 500mg",
                "price_ugx": 6000,
                "stock_level": "Low",
                "distance_km": 2.0
            }
        ]
    
    def verify_drug(self, qr_code):
        return self.drugs.get(qr_code, None)
    
    def search_medicine(self, medicine_name, location=None):
        results = [item for item in self.inventory if medicine_name.lower() in item["medicine"].lower()]
        return sorted(results, key=lambda x: x["price_ugx"])

def main(page: ft.Page):
    page.title = "Uganda Pharma Tracker"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.bgcolor = "#f5f5f5"
    
    drug_service = MockDrugService()
    
    # State variables
    current_view = "home"
    scan_result = None
    search_results = []
    
    # Home View
    def create_home_view():
        return ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Text("🇺🇬 Uganda Pharma Tracker", size=28, weight="bold", color="#1a5f7a"),
                    ft.Text("Verify Drug Authenticity & Find Medicines", size=16, color="#666"),
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#ffffff",
                padding=30,
                border_radius=15,
                shadow=ft.BoxShadow(blur_radius=10, color=ft.colors.with_opacity(0.1, ft.colors.BLACK)),
                margin=ft.margin.only(bottom=20)
            ),
            
            ft.Container(
                content=ft.ElevatedButton(
                    content=ft.Row([
                        ft.Icon(ft.icons.QR_CODE_SCANNER, color="#ffffff"),
                        ft.Text("Scan QR/Barcode", size=18, color="#ffffff", weight="bold")
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    on_click=lambda e: change_view("scan"),
                    bgcolor="#1a5f7a",
                    height=60,
                    width=page.width - 40 if page.width else 300,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))
                ),
                alignment=ft.alignment.center,
                margin=ft.margin.only(bottom=15)
            ),
            
            ft.Container(
                content=ft.ElevatedButton(
                    content=ft.Row([
                        ft.Icon(ft.icons.SEARCH, color="#ffffff"),
                        ft.Text("Search Medicine", size=18, color="#ffffff", weight="bold")
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    on_click=lambda e: change_view("search"),
                    bgcolor="#2e8b57",
                    height=60,
                    width=page.width - 40 if page.width else 300,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))
                ),
                alignment=ft.alignment.center,
                margin=ft.margin.only(bottom=15)
            ),
            
            ft.Container(
                content=ft.ElevatedButton(
                    content=ft.Row([
                        ft.Icon(ft.icons.LOCATION_ON, color="#ffffff"),
                        ft.Text("Nearby Pharmacies", size=18, color="#ffffff", weight="bold")
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    on_click=lambda e: change_view("nearby"),
                    bgcolor="#ff6b35",
                    height=60,
                    width=page.width - 40 if page.width else 300,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))
                ),
                alignment=ft.alignment.center,
            ),
        ], spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    
    # Scan View
    def create_scan_view():
        scan_input = ft.TextField(
            label="Enter QR/Barcode or Batch Number",
            hint_text="e.g., QR123456789",
            width=page.width - 40 if page.width else 300,
            border=ft.InputBorder.UNDERLINE,
            multiline=False
        )
        
        result_container = ft.Container(visible=False)
        
        def verify_drug(e):
            qr_code = scan_input.value.strip()
            if not qr_code:
                page.snack_bar = ft.SnackBar(ft.Text("Please enter a QR code or batch number"))
                page.snack_bar.open = True
                page.update()
                return
            
            drug_info = drug_service.verify_drug(qr_code)
            
            if drug_info:
                status_color = "#2e8b57" if drug_info["status"] == "AUTHENTIC" else "#dc3545"
                status_icon = ft.icons.VERIFIED_USER if drug_info["status"] == "AUTHENTIC" else ft.icons.WARNING
                
                result_container.content = ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Icon(status_icon, color=status_color, size=40),
                            ft.Text(drug_info["status"], size=20, weight="bold", color=status_color)
                        ], alignment=ft.MainAxisAlignment.CENTER),
                        ft.Divider(),
                        ft.Text(f"💊 {drug_info['name']}", size=18, weight="bold"),
                        ft.Text(f"🏭 Manufacturer: {drug_info['manufacturer']}", size=14),
                        ft.Text(f"📦 Batch: {drug_info['batch_number']}", size=14),
                        ft.Text(f"📅 Expiry: {drug_info['expiry_date']}", size=14),
                        ft.Text(f"✅ NDA Approved: {'Yes' if drug_info['nda_approved'] else 'No'}", size=14, color=status_color),
                    ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    bgcolor="#ffffff",
                    padding=20,
                    border_radius=12,
                    border=ft.border.all(2, status_color),
                    width=page.width - 40 if page.width else 300
                )
                result_container.visible = True
            else:
                result_container.content = ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.icons.ERROR_OUTLINE, color="#dc3545", size=40),
                        ft.Text("Drug Not Found", size=18, weight="bold", color="#dc3545"),
                        ft.Text("This drug is not registered with NDA Uganda", size=14, color="#666"),
                    ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    bgcolor="#ffffff",
                    padding=20,
                    border_radius=12,
                    border=ft.border.all(2, "#dc3545"),
                    width=page.width - 40 if page.width else 300
                )
                result_container.visible = True
            
            page.update()
        
        return ft.Column([
            ft.Text("Scan Drug", size=24, weight="bold", color="#1a5f7a"),
            ft.Text("Enter QR code, barcode, or batch number to verify authenticity", size=14, color="#666"),
            ft.Container(height=20),
            scan_input,
            ft.Container(height=10),
            ft.ElevatedButton(
                "Verify Drug",
                on_click=verify_drug,
                bgcolor="#1a5f7a",
                color="#ffffff",
                width=page.width - 40 if page.width else 300,
                height=50,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
            ),
            ft.Container(height=20),
            ft.Text("Or use camera scanner:", size=14, color="#666"),
            ft.Container(height=10),
            ft.Container(
                content=ft.Column([
                    ft.Icon(ft.icons.QR_CODE_SCANNER, size=80, color="#cccccc"),
                    ft.Text("Camera Scanner", size=16, color="#999"),
                    ft.Text("Tap to activate camera", size=12, color="#999"),
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#f0f0f0",
                border=ft.border.all(2, "#cccccc", ft.BorderStroke.DASHED),
                border_radius=12,
                width=page.width - 40 if page.width else 300,
                height=200,
                on_click=lambda e: scan_input.focus()
            ),
            ft.Container(height=20),
            result_container,
        ], spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    
    # Search View
    def create_search_view():
        search_input = ft.TextField(
            label="Search Medicine",
            hint_text="e.g., Paracetamol",
            width=page.width - 40 if page.width else 300,
            border=ft.InputBorder.UNDERLINE,
            multiline=False
        )
        
        results_list = ft.Column([], spacing=10)
        results_container = ft.Container(content=results_list, visible=False)
        
        def search_medicine(e):
            medicine_name = search_input.value.strip()
            if not medicine_name:
                page.snack_bar = ft.SnackBar(ft.Text("Please enter a medicine name"))
                page.snack_bar.open = True
                page.update()
                return
            
            results = drug_service.search_medicine(medicine_name)
            
            if results:
                results_list.controls = []
                for i, item in enumerate(results):
                    stock_colors = {"High": "#2e8b57", "Medium": "#ffa500", "Low": "#dc3545"}
                    stock_color = stock_colors.get(item["stock_level"], "#666")
                    
                    results_list.controls.append(
                        ft.Container(
                            content=ft.Column([
                                ft.Row([
                                    ft.Column([
                                        ft.Text(item["medicine"], size=16, weight="bold"),
                                        ft.Text(f"📍 {item['facility_name']}", size=14, color="#666"),
                                        ft.Text(f"🏥 {item['facility_type']}", size=12, color="#999"),
                                    ], expand=True),
                                    ft.Column([
                                        ft.Text(f"{item['price_ugx']:,} UGX", size=18, weight="bold", color="#1a5f7a"),
                                        ft.Text(f"📦 {item['stock_level']}", size=12, color=stock_color),
                                        ft.Text(f"📏 {item['distance_km']} km", size=12, color="#666"),
                                    ], horizontal_alignment=ft.CrossAxisAlignment.END),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.ElevatedButton(
                                    "Get Directions",
                                    icon=ft.icons.DIRECTIONS,
                                    width=150,
                                    height=35,
                                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))
                                ),
                            ], spacing=5),
                            bgcolor="#ffffff",
                            padding=15,
                            border_radius=10,
                            border=ft.border.all(1, "#e0e0e0"),
                        )
                    )
                
                results_container.visible = True
            else:
                results_list.controls = [
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.icons.SEARCH_OFF, size=40, color="#cccccc"),
                            ft.Text("No medicines found", size=16, color="#666"),
                            ft.Text("Try searching with a different name", size=14, color="#999"),
                        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        bgcolor="#ffffff",
                        padding=30,
                        border_radius=10,
                        width=page.width - 40 if page.width else 300
                    )
                ]
                results_container.visible = True
            
            page.update()
        
        return ft.Column([
            ft.Text("Search Medicine", size=24, weight="bold", color="#1a5f7a"),
            ft.Text("Find nearby pharmacies with your required medicine", size=14, color="#666"),
            ft.Container(height=20),
            search_input,
            ft.Container(height=10),
            ft.ElevatedButton(
                "Search",
                on_click=search_medicine,
                bgcolor="#2e8b57",
                color="#ffffff",
                width=page.width - 40 if page.width else 300,
                height=50,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
            ),
            ft.Container(height=20),
            results_container,
        ], spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    
    # Nearby View
    def create_nearby_view():
        facilities = [
            {"name": "Kampala Pharmacy", "type": "Pharmacy", "distance": "0.5 km", "medicines": 150},
            {"name": "City Clinic", "type": "Clinic", "distance": "1.2 km", "medicines": 85},
            {"name": "HealthPlus Hospital", "type": "Hospital", "distance": "2.0 km", "medicines": 300},
            {"name": "Community Health Center", "type": "Clinic", "distance": "2.5 km", "medicines": 60},
        ]
        
        facilities_list = ft.Column([], spacing=10)
        
        for facility in facilities:
            type_icons = {"Pharmacy": ft.icons.LOCATION_CITY, "Clinic": ft.icons.MEDICAL_SERVICES, "Hospital": ft.icons.HOSPITAL}
            type_colors = {"Pharmacy": "#1a5f7a", "Clinic": "#2e8b57", "Hospital": "#ff6b35"}
            
            facilities_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Container(
                            content=ft.Icon(type_icons.get(facility["type"], ft.icons.STORE), color="#ffffff", size=24),
                            bgcolor=type_colors.get(facility["type"], "#666"),
                            padding=10,
                            border_radius=8
                        ),
                        ft.Column([
                            ft.Text(facility["name"], size=16, weight="bold"),
                            ft.Text(f"{facility['type']} • {facility['distance']} away", size=14, color="#666"),
                            ft.Text(f"💊 {facility['medicines']} medicines in stock", size=12, color="#2e8b57"),
                        ], expand=True),
                        ft.IconButton(ft.icons.ARROW_FORWARD_IOS, icon_size=16),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor="#ffffff",
                    padding=15,
                    border_radius=10,
                    border=ft.border.all(1, "#e0e0e0"),
                )
            )
        
        return ft.Column([
            ft.Text("Nearby Facilities", size=24, weight="bold", color="#1a5f7a"),
            ft.Text("Pharmacies and clinics near your location", size=14, color="#666"),
            ft.Container(height=20),
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.MY_LOCATION, color="#1a5f7a"),
                    ft.Text("Current Location: Kampala, Uganda", size=14, color="#666"),
                ]),
                bgcolor="#e3f2fd",
                padding=10,
                border_radius=8,
                margin=ft.margin.only(bottom=15)
            ),
            facilities_list,
        ], spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    
    # Navigation
    def change_view(view_name):
        nonlocal current_view
        current_view = view_name
        page.views.clear()
        
        if view_name == "home":
            page.views.append(ft.View("/", [app_bar, create_home_view()], bgcolor="#f5f5f5"))
        elif view_name == "scan":
            page.views.append(ft.View("/scan", [app_bar, create_scan_view()], bgcolor="#f5f5f5"))
        elif view_name == "search":
            page.views.append(ft.View("/search", [app_bar, create_search_view()], bgcolor="#f5f5f5"))
        elif view_name == "nearby":
            page.views.append(ft.View("/nearby", [app_bar, create_nearby_view()], bgcolor="#f5f5f5"))
        
        page.update()
    
    app_bar = ft.AppBar(
        title=ft.Text("🇺🇬 Pharma Tracker", color="#ffffff"),
        bgcolor="#1a5f7a",
        actions=[
            ft.IconButton(ft.icons.HOME, on_click=lambda e: change_view("home")),
        ]
    )
    
    # Initialize home view
    page.views.append(ft.View("/", [app_bar, create_home_view()], bgcolor="#f5f5f5"))
    page.update()

ft.app(target=main)
