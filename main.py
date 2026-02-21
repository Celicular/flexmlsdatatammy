import json
import math
from datetime import datetime, timedelta
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from getTotalMLSProps import get_total_mls_props
from getRealProps import get_real_props
from parsePropsResponse import parse_flexmls_cards


class PropertyManager:
    """Manages MLS property operations."""
    
    ITEMS_PER_PAGE = 10
    
    # Property type mapping (A-H)
    PROPERTY_TYPES = {
        'A': 'Residential',
        'B': 'Condo',
        'C': 'Land',
        'D': 'Commercial',
        'E': 'Res - Other Island',
        'F': 'Condo - Other Island',
        'G': 'Land - Other Island',
        'H': 'Comm - Other Island'
    }
    
    def __init__(self):
        self.total_props = None
        self.parsed_props = []
    
    def fetch_total_properties(self):
        """Fetch and store total MLS properties count."""
        self.total_props = get_total_mls_props()
        return self.total_props
    
    def calculate_pages(self):
        """Calculate number of pages needed based on total properties."""
        if self.total_props is None:
            return 0
        return math.ceil(self.total_props / self.ITEMS_PER_PAGE)
    
    def fetch_all_pages(self):
        """Fetch and parse all pages of properties in parallel."""
        num_pages = self.calculate_pages()
        print(f"Total properties: {self.total_props}")
        print(f"Pages to fetch: {num_pages}\n")
        
        def fetch_and_parse_page(page):
            """Helper function to fetch and parse a single page."""
            try:
                response_text = get_real_props(page=page)
                parsed = parse_flexmls_cards(response_text)
                return parsed
            except Exception as e:
                tqdm.write(f"Error on page {page}: {e}")
                return []
        
        # Use ThreadPoolExecutor to fetch up to 10 pages at once
        with ThreadPoolExecutor(max_workers=10) as executor:
            # Submit all tasks
            future_to_page = {executor.submit(fetch_and_parse_page, page): page 
                            for page in range(1, num_pages + 1)}
            
            # Process results as they complete
            for future in tqdm(as_completed(future_to_page), total=num_pages, desc="Fetching pages", unit="page"):
                parsed = future.result()
                self.parsed_props.extend(parsed)
    
    def get_property_type_breakdown(self):
        """Get count breakdown by property type."""
        breakdown = {}
        for prop in self.parsed_props:
            prop_type = prop.get('PropertyType', 'Unknown')
            prop_type_name = self.PROPERTY_TYPES.get(prop_type, prop_type)
            key = f"{prop_type} - {prop_type_name}"
            breakdown[key] = breakdown.get(key, 0) + 1
        
        return breakdown
    
    def save_properties_to_json(self, filename="properties.json"):
        """Save all parsed properties to JSON file with metadata."""
        if not self.parsed_props:
            print("No properties to save")
            return
        
        # Map PropertyType codes to names
        for prop in self.parsed_props:
            if 'PropertyType' in prop:
                prop['PropertyType'] = self.PROPERTY_TYPES.get(prop['PropertyType'], prop['PropertyType'])
            
            if 'StandardFields' in prop and 'PropertyType' in prop['StandardFields']:
                prop['StandardFields']['PropertyType'] = self.PROPERTY_TYPES.get(
                    prop['StandardFields']['PropertyType'], 
                    prop['StandardFields']['PropertyType']
                )
            
            if 'StreetAddress' in prop:
                prop['Name'] = prop.pop('StreetAddress')
        
        # Create output with metadata including last_synced timestamp
        output = {
            "metadata": {
                "total_properties": len(self.parsed_props),
                "property_type_breakdown": self.get_property_type_breakdown(),
                "property_type_mapping": self.PROPERTY_TYPES,
                "last_synced": datetime.now().isoformat()
            },
            "properties": self.parsed_props
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"\nTotal properties saved: {len(self.parsed_props)}")
        print(f"Property type breakdown:")
        for ptype, count in output["metadata"]["property_type_breakdown"].items():
            print(f"  {ptype}: {count}")
        print(f"Properties saved to {filename}")
        print(f"Last synced: {output['metadata']['last_synced']}")
    
    def display_count(self):
        """Display the total properties count."""
        if self.total_props is not None:
            print(f"Total MLS Properties: {self.total_props}")
        else:
            print("Failed to retrieve property count")
    
    def check_and_resync_if_needed(self, filename="properties.json", hours=2):
        """Check if last sync is older than specified hours, return True if resync needed."""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                last_synced = data.get("metadata", {}).get("last_synced")
                
                if last_synced:
                    last_sync_time = datetime.fromisoformat(last_synced)
                    time_since_sync = datetime.now() - last_sync_time
                    
                    if time_since_sync > timedelta(hours=hours):
                        print(f"Last sync was {time_since_sync.total_seconds() / 3600:.2f} hours ago - resyncing...")
                        return True
                    else:
                        print(f"Last sync was {time_since_sync.total_seconds() / 3600:.2f} hours ago - no resync needed")
                        return False
                else:
                    print("No last_synced timestamp found - resyncing...")
                    return True
        except FileNotFoundError:
            print("Properties file not found - syncing...")
            return True
        except Exception as e:
            print(f"Error checking sync status: {e} - resyncing...")
            return True


if __name__ == "__main__":
    manager = PropertyManager()
    
    # Check if resync is needed
    if manager.check_and_resync_if_needed():
        print("\nStarting full sync...")
        manager.fetch_total_properties()
        manager.display_count()
        manager.fetch_all_pages()
        manager.save_properties_to_json()
    else:
        print("Using cached data from properties.json")

