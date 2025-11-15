"""
PhonePe Pulse Data Extraction Module

This module handles extraction and transformation of PhonePe Pulse data
from JSON files into structured pandas DataFrames.
"""

import os
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PhonePeDataExtractor:
    """Extract and transform PhonePe Pulse data from JSON files."""

    def __init__(self, data_path: str = "./phonepe_data/data"):
        """
        Initialize the data extractor.

        Args:
            data_path: Path to the PhonePe Pulse data directory
        """
        self.data_path = Path(data_path)
        if not self.data_path.exists():
            raise ValueError(f"Data path does not exist: {data_path}")

        logger.info(f"Initialized PhonePeDataExtractor with path: {data_path}")

    def _read_json_file(self, file_path: Path) -> Dict:
        """Read and parse a JSON file."""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            return None

    def _extract_state_year_quarter(self, file_path: Path) -> Tuple[str, int, int]:
        """Extract state, year, and quarter from file path."""
        parts = file_path.parts

        # Find year and quarter from path
        year = int(parts[-2])
        quarter = int(parts[-1].replace('.json', ''))

        # Find state from path (if exists)
        state = None
        if 'state' in parts:
            state_idx = parts.index('state') + 1
            if state_idx < len(parts):
                state = parts[state_idx].replace('-', ' ').title()

        return state, year, quarter

    # =========================================================================
    # AGGREGATED DATA EXTRACTION
    # =========================================================================

    def extract_aggregated_transactions(self) -> pd.DataFrame:
        """Extract aggregated transaction data."""
        logger.info("Extracting aggregated transaction data...")
        records = []

        # Country level data
        country_path = self.data_path / "aggregated" / "transaction" / "country" / "india"
        for year_dir in country_path.glob("*"):
            if year_dir.is_dir():
                for quarter_file in year_dir.glob("*.json"):
                    data = self._read_json_file(quarter_file)
                    if data and 'data' in data:
                        year = int(year_dir.name)
                        quarter = int(quarter_file.stem)

                        for trans in data['data'].get('transactionData', []):
                            for instrument in trans.get('paymentInstruments', []):
                                records.append({
                                    'state': None,  # Country level
                                    'year': year,
                                    'quarter': quarter,
                                    'transaction_type': trans['name'],
                                    'transaction_count': instrument['count'],
                                    'transaction_amount': instrument['amount']
                                })

        # State level data
        state_path = self.data_path / "aggregated" / "transaction" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    for trans in data['data'].get('transactionData', []):
                                        for instrument in trans.get('paymentInstruments', []):
                                            records.append({
                                                'state': state_name,
                                                'year': year,
                                                'quarter': quarter,
                                                'transaction_type': trans['name'],
                                                'transaction_count': instrument['count'],
                                                'transaction_amount': instrument['amount']
                                            })

        df = pd.DataFrame(records)
        logger.info(f"Extracted {len(df)} aggregated transaction records")
        return df

    def extract_aggregated_users(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Extract aggregated user data and device data."""
        logger.info("Extracting aggregated user data...")
        user_records = []
        device_records = []

        # Country level data
        country_path = self.data_path / "aggregated" / "user" / "country" / "india"
        for year_dir in country_path.glob("*"):
            if year_dir.is_dir():
                for quarter_file in year_dir.glob("*.json"):
                    data = self._read_json_file(quarter_file)
                    if data and 'data' in data:
                        year = int(year_dir.name)
                        quarter = int(quarter_file.stem)

                        aggregated = data['data'].get('aggregated', {})
                        user_records.append({
                            'state': None,
                            'year': year,
                            'quarter': quarter,
                            'registered_users': aggregated.get('registeredUsers', 0),
                            'app_opens': aggregated.get('appOpens', 0)
                        })

                        # Device data
                        devices = data['data'].get('usersByDevice')
                        if devices:
                            for device in devices:
                                device_records.append({
                                    'state': None,
                                    'year': year,
                                    'quarter': quarter,
                                    'brand': device['brand'],
                                    'user_count': device['count'],
                                    'user_percentage': device.get('percentage')
                                })

        # State level data
        state_path = self.data_path / "aggregated" / "user" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    aggregated = data['data'].get('aggregated', {})
                                    user_records.append({
                                        'state': state_name,
                                        'year': year,
                                        'quarter': quarter,
                                        'registered_users': aggregated.get('registeredUsers', 0),
                                        'app_opens': aggregated.get('appOpens', 0)
                                    })

                                    # Device data
                                    devices = data['data'].get('usersByDevice')
                                    if devices:
                                        for device in devices:
                                            device_records.append({
                                                'state': state_name,
                                                'year': year,
                                                'quarter': quarter,
                                                'brand': device['brand'],
                                                'user_count': device['count'],
                                                'user_percentage': device.get('percentage')
                                            })

        user_df = pd.DataFrame(user_records)
        device_df = pd.DataFrame(device_records)
        logger.info(f"Extracted {len(user_df)} user records and {len(device_df)} device records")
        return user_df, device_df

    def extract_aggregated_insurance(self) -> pd.DataFrame:
        """Extract aggregated insurance data."""
        logger.info("Extracting aggregated insurance data...")
        records = []

        # Country level data
        country_path = self.data_path / "aggregated" / "insurance" / "country" / "india"
        for year_dir in country_path.glob("*"):
            if year_dir.is_dir():
                for quarter_file in year_dir.glob("*.json"):
                    data = self._read_json_file(quarter_file)
                    if data and 'data' in data:
                        year = int(year_dir.name)
                        quarter = int(quarter_file.stem)

                        for trans in data['data'].get('transactionData', []):
                            for instrument in trans.get('paymentInstruments', []):
                                records.append({
                                    'state': None,
                                    'year': year,
                                    'quarter': quarter,
                                    'transaction_type': trans['name'],
                                    'transaction_count': instrument['count'],
                                    'transaction_amount': instrument['amount']
                                })

        # State level data
        state_path = self.data_path / "aggregated" / "insurance" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    for trans in data['data'].get('transactionData', []):
                                        for instrument in trans.get('paymentInstruments', []):
                                            records.append({
                                                'state': state_name,
                                                'year': year,
                                                'quarter': quarter,
                                                'transaction_type': trans['name'],
                                                'transaction_count': instrument['count'],
                                                'transaction_amount': instrument['amount']
                                            })

        df = pd.DataFrame(records)
        logger.info(f"Extracted {len(df)} aggregated insurance records")
        return df

    # =========================================================================
    # MAP DATA EXTRACTION
    # =========================================================================

    def extract_map_transactions(self) -> pd.DataFrame:
        """Extract map transaction data (district level)."""
        logger.info("Extracting map transaction data...")
        records = []

        state_path = self.data_path / "map" / "transaction" / "hover" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    for district_data in data['data'].get('hoverDataList', []):
                                        district_name = district_data['name'].replace(' district', '').title()
                                        for metric in district_data.get('metric', []):
                                            records.append({
                                                'state': state_name,
                                                'district': district_name,
                                                'year': year,
                                                'quarter': quarter,
                                                'transaction_count': metric['count'],
                                                'transaction_amount': metric['amount']
                                            })

        df = pd.DataFrame(records)
        logger.info(f"Extracted {len(df)} map transaction records")
        return df

    def extract_map_users(self) -> pd.DataFrame:
        """Extract map user data (district level)."""
        logger.info("Extracting map user data...")
        records = []

        state_path = self.data_path / "map" / "user" / "hover" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    for district_name, district_data in data['data'].get('hoverData', {}).items():
                                        records.append({
                                            'state': state_name,
                                            'district': district_name.replace('-', ' ').title(),
                                            'year': year,
                                            'quarter': quarter,
                                            'registered_users': district_data.get('registeredUsers', 0),
                                            'app_opens': district_data.get('appOpens', 0)
                                        })

        df = pd.DataFrame(records)
        logger.info(f"Extracted {len(df)} map user records")
        return df

    def extract_map_insurance(self) -> pd.DataFrame:
        """Extract map insurance data (district level)."""
        logger.info("Extracting map insurance data...")
        records = []

        state_path = self.data_path / "map" / "insurance" / "hover" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    for district_data in data['data'].get('hoverDataList', []):
                                        district_name = district_data['name'].replace(' district', '').title()
                                        for metric in district_data.get('metric', []):
                                            records.append({
                                                'state': state_name,
                                                'district': district_name,
                                                'year': year,
                                                'quarter': quarter,
                                                'transaction_count': metric['count'],
                                                'transaction_amount': metric['amount']
                                            })

        df = pd.DataFrame(records)
        logger.info(f"Extracted {len(df)} map insurance records")
        return df

    # =========================================================================
    # TOP DATA EXTRACTION
    # =========================================================================

    def extract_top_transactions(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Extract top transaction data (districts and pincodes)."""
        logger.info("Extracting top transaction data...")
        district_records = []
        pincode_records = []

        state_path = self.data_path / "top" / "transaction" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    # Districts
                                    for idx, district in enumerate(data['data'].get('districts', []), 1):
                                        district_records.append({
                                            'state': state_name,
                                            'district': district['entityName'].title(),
                                            'year': year,
                                            'quarter': quarter,
                                            'transaction_count': district['metric']['count'],
                                            'transaction_amount': district['metric']['amount'],
                                            'rank_position': idx
                                        })

                                    # Pincodes
                                    for idx, pincode in enumerate(data['data'].get('pincodes', []), 1):
                                        pincode_records.append({
                                            'state': state_name,
                                            'pincode': pincode['entityName'],
                                            'year': year,
                                            'quarter': quarter,
                                            'transaction_count': pincode['metric']['count'],
                                            'transaction_amount': pincode['metric']['amount'],
                                            'rank_position': idx
                                        })

        district_df = pd.DataFrame(district_records)
        pincode_df = pd.DataFrame(pincode_records)
        logger.info(f"Extracted {len(district_df)} top district and {len(pincode_df)} top pincode transaction records")
        return district_df, pincode_df

    def extract_top_users(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Extract top user data (districts and pincodes)."""
        logger.info("Extracting top user data...")
        district_records = []
        pincode_records = []

        state_path = self.data_path / "top" / "user" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    # Districts
                                    for idx, district in enumerate(data['data'].get('districts', []), 1):
                                        district_records.append({
                                            'state': state_name,
                                            'district': district['name'].title(),
                                            'year': year,
                                            'quarter': quarter,
                                            'registered_users': district['registeredUsers'],
                                            'rank_position': idx
                                        })

                                    # Pincodes
                                    for idx, pincode in enumerate(data['data'].get('pincodes', []), 1):
                                        pincode_records.append({
                                            'state': state_name,
                                            'pincode': pincode['name'],
                                            'year': year,
                                            'quarter': quarter,
                                            'registered_users': pincode['registeredUsers'],
                                            'rank_position': idx
                                        })

        district_df = pd.DataFrame(district_records)
        pincode_df = pd.DataFrame(pincode_records)
        logger.info(f"Extracted {len(district_df)} top district and {len(pincode_df)} top pincode user records")
        return district_df, pincode_df

    def extract_top_insurance(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Extract top insurance data (districts and pincodes)."""
        logger.info("Extracting top insurance data...")
        district_records = []
        pincode_records = []

        state_path = self.data_path / "top" / "insurance" / "country" / "india" / "state"
        if state_path.exists():
            for state_dir in state_path.glob("*"):
                if state_dir.is_dir():
                    state_name = state_dir.name.replace('-', ' ').title()
                    for year_dir in state_dir.glob("*"):
                        if year_dir.is_dir():
                            for quarter_file in year_dir.glob("*.json"):
                                data = self._read_json_file(quarter_file)
                                if data and 'data' in data:
                                    year = int(year_dir.name)
                                    quarter = int(quarter_file.stem)

                                    # Districts
                                    for idx, district in enumerate(data['data'].get('districts', []), 1):
                                        district_records.append({
                                            'state': state_name,
                                            'district': district['entityName'].title(),
                                            'year': year,
                                            'quarter': quarter,
                                            'transaction_count': district['metric']['count'],
                                            'transaction_amount': district['metric']['amount'],
                                            'rank_position': idx
                                        })

                                    # Pincodes
                                    for idx, pincode in enumerate(data['data'].get('pincodes', []), 1):
                                        pincode_records.append({
                                            'state': state_name,
                                            'pincode': pincode['entityName'],
                                            'year': year,
                                            'quarter': quarter,
                                            'transaction_count': pincode['metric']['count'],
                                            'transaction_amount': pincode['metric']['amount'],
                                            'rank_position': idx
                                        })

        district_df = pd.DataFrame(district_records)
        pincode_df = pd.DataFrame(pincode_records)
        logger.info(f"Extracted {len(district_df)} top district and {len(pincode_df)} top pincode insurance records")
        return district_df, pincode_df

    def extract_all_data(self) -> Dict[str, pd.DataFrame]:
        """Extract all PhonePe Pulse data and return as dictionary of DataFrames."""
        logger.info("Starting full data extraction...")

        # Aggregated data
        agg_trans_df = self.extract_aggregated_transactions()
        agg_user_df, agg_device_df = self.extract_aggregated_users()
        agg_ins_df = self.extract_aggregated_insurance()

        # Map data
        map_trans_df = self.extract_map_transactions()
        map_user_df = self.extract_map_users()
        map_ins_df = self.extract_map_insurance()

        # Top data
        top_trans_dist_df, top_trans_pin_df = self.extract_top_transactions()
        top_user_dist_df, top_user_pin_df = self.extract_top_users()
        top_ins_dist_df, top_ins_pin_df = self.extract_top_insurance()

        return {
            'aggregated_transaction': agg_trans_df,
            'aggregated_user': agg_user_df,
            'aggregated_user_device': agg_device_df,
            'aggregated_insurance': agg_ins_df,
            'map_transaction': map_trans_df,
            'map_user': map_user_df,
            'map_insurance': map_ins_df,
            'top_transaction_district': top_trans_dist_df,
            'top_transaction_pincode': top_trans_pin_df,
            'top_user_district': top_user_dist_df,
            'top_user_pincode': top_user_pin_df,
            'top_insurance_district': top_ins_dist_df,
            'top_insurance_pincode': top_ins_pin_df
        }


if __name__ == "__main__":
    # Test the extractor
    extractor = PhonePeDataExtractor()
    all_data = extractor.extract_all_data()

    print("\n" + "="*60)
    print("DATA EXTRACTION SUMMARY")
    print("="*60)
    for table_name, df in all_data.items():
        print(f"{table_name:35} : {len(df):8,} records")
    print("="*60)
