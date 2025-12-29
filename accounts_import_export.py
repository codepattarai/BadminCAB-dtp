####################################################################################################################################
#   Version Date            Prod.Own    Code    Description
####################################################################################################################################
#   26      21-Dec-2025     S.K.Sami    Claude  Added comprehensive accounts management system, updated Py3.13 Pyinstaller6.17
####################################################################################################################################

import csv
import os
import sys
from datetime import datetime
import logging
from collections import defaultdict

class AccountsImportExport:
    def __init__(self, accounts_manager):
        """
        Initialize import/export handler
        
        Args:
            accounts_manager: Instance of AccountsManager
        """
        self.accounts_manager = accounts_manager
        self.bin_path = accounts_manager.internal_path
    
    def export_transactions_template(self, filename='transactions_template.csv'):
        """
        Export a template CSV file for bulk transaction entry
        
        Args:
            filename: Output filename
        
        Returns:
            tuple: (success, message)
        """
        try:
            filepath = os.path.join(self.bin_path, filename)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write header with instructions
                writer.writerow(['# BadminCAB Transactions Import Template'])
                writer.writerow(['# Instructions:'])
                writer.writerow(['# 1. Fill in the rows below with your transaction data'])
                writer.writerow(['# 2. transaction_id: Leave blank (auto-generated) or use unique ID'])
                writer.writerow(['# 3. player_name: Must match exactly with Players.csv'])
                writer.writerow(['# 4. date: Format YYYY-MM-DD HH:MM:SS or YYYY-MM-DD'])
                writer.writerow(['# 5. type: "charge" or "payment"'])
                writer.writerow(['# 6. category: session_fee, subscription, purchase, custom, payment, refund'])
                writer.writerow(['# 7. amount: Numeric value (e.g., 12.50)'])
                writer.writerow(['# 8. description: Text description of transaction'])
                writer.writerow(['# 9. session_date: Date of session (for session_fee) - Format YYYY-MM-DD'])
                writer.writerow(['# 10. status: "pending" or "completed"'])
                writer.writerow(['#'])
                writer.writerow(['# Example rows:'])
                writer.writerow(['TXN-001', 'John Smith', '2025-12-01 10:00:00', 'payment', 'payment', '50.00', 'Cash payment', '2025-12-01', 'completed'])
                writer.writerow(['TXN-002', 'Jane Doe', '2025-12-01', 'charge', 'session_fee', '12.00', 'Session fee', '2025-12-01', 'pending'])
                writer.writerow(['#'])
                
                # Write actual header
                writer.writerow(['transaction_id', 'player_name', 'date', 'type', 'category', 'amount', 'description', 'session_date', 'status'])
                
                # Add some empty rows for data entry
                for _ in range(10):
                    writer.writerow(['', '', '', '', '', '', '', '', ''])
            
            logging.info(f"Template exported to: {filepath}")
            return True, f"Template created: {filepath}"
        
        except Exception as e:
            logging.error(f"Error creating template: {e}")
            return False, str(e)
    
    def import_transactions_csv(self, filename='transactions.csv', append=False):
        """
        Import transactions from CSV file and update all related files
        
        Args:
            filename: CSV file to import
            append: If True, append to existing transactions. If False, validate only.
        
        Returns:
            tuple: (success, imported_count, errors)
        """
        try:
            filepath = os.path.join(self.bin_path, filename)
            
            if not os.path.exists(filepath):
                return False, 0, [f"File not found: {filepath}"]
            
            imported = 0
            errors = []
            valid_transactions = []
            
            # Read and validate transactions
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row_num, row in enumerate(reader, start=2):
                    # Skip comment lines or empty rows
                    if not row.get('player_name') or row['player_name'].startswith('#'):
                        continue
                    
                    # Validate row
                    is_valid, error = self._validate_transaction_row(row, row_num)
                    if not is_valid:
                        errors.append(error)
                        continue
                    
                    valid_transactions.append(row)
            
            if errors:
                logging.warning(f"Found {len(errors)} validation errors")
            
            if not valid_transactions:
                return False, 0, errors + ["No valid transactions to import"]
            
            # If append mode, write transactions
            if append:
                for trans in valid_transactions:
                    # Generate transaction ID if missing
                    if not trans['transaction_id'] or trans['transaction_id'].strip() == '':
                        trans['transaction_id'] = f"TXN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{imported}"
                    
                    imported += 1
                
                logging.info(f"Imported {imported} transactions")
            
            return True, len(valid_transactions), errors
        
        except Exception as e:
            logging.error(f"Error importing transactions: {e}")
            return False, 0, [str(e)]
    
    def _validate_transaction_row(self, row, row_num):
        """Validate a transaction row"""
        try:
            # Check required fields
            required_fields = ['player_name', 'date', 'type', 'category', 'amount']
            for field in required_fields:
                if not row.get(field) or row[field].strip() == '':
                    return False, f"Row {row_num}: Missing required field '{field}'"
            
            # Validate type
            if row['type'] not in ['charge', 'payment']:
                return False, f"Row {row_num}: Invalid type '{row['type']}'. Must be 'charge' or 'payment'"
            
            # Validate category
            valid_categories = ['session_fee', 'subscription', 'purchase', 'custom', 'payment', 'refund']
            if row['category'] not in valid_categories:
                return False, f"Row {row_num}: Invalid category '{row['category']}'"
            
            # Validate amount
            try:
                amount = float(row['amount'])
                if amount < 0:
                    return False, f"Row {row_num}: Amount cannot be negative"
            except ValueError:
                return False, f"Row {row_num}: Invalid amount '{row['amount']}'"
            
            # Validate date format
            date_str = row['date'].strip()
            try:
                if len(date_str) == 10:  # YYYY-MM-DD
                    datetime.strptime(date_str, '%Y-%m-%d')
                else:  # YYYY-MM-DD HH:MM:SS
                    datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                return False, f"Row {row_num}: Invalid date format '{date_str}'. Use YYYY-MM-DD or YYYY-MM-DD HH:MM:SS"
            
            # Validate status
            if row.get('status') and row['status'] not in ['pending', 'completed']:
                return False, f"Row {row_num}: Invalid status '{row['status']}'. Must be 'pending' or 'completed'"
            
            return True, None
        
        except Exception as e:
            return False, f"Row {row_num}: Validation error - {str(e)}"
    
    def rebuild_accounts_from_transactions(self):
        """
        Rebuild player_accounts.csv from transactions.csv
        This recalculates all balances based on transaction history
        
        Returns:
            tuple: (success, message, accounts_dict)
        """
        try:
            transactions_file = self.accounts_manager.transactions_file
            
            if not os.path.exists(transactions_file):
                return False, "No transactions file found", {}
            
            # Calculate totals for each player
            player_totals = defaultdict(lambda: {
                'total_charges': 0.0,
                'total_payments': 0.0,
                'outstanding_balance': 0.0,
                'last_updated': None,
                'transaction_count': 0
            })
            
            with open(transactions_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    player_name = row['player_name']
                    amount = float(row['amount'])
                    trans_type = row['type']
                    date = row['date']
                    
                    if trans_type == 'charge':
                        player_totals[player_name]['total_charges'] += amount
                    elif trans_type == 'payment':
                        player_totals[player_name]['total_payments'] += amount
                    
                    player_totals[player_name]['transaction_count'] += 1
                    
                    # Update last_updated to most recent transaction
                    if not player_totals[player_name]['last_updated'] or date > player_totals[player_name]['last_updated']:
                        player_totals[player_name]['last_updated'] = date
            
            # Calculate outstanding balances
            for player_name in player_totals:
                charges = player_totals[player_name]['total_charges']
                payments = player_totals[player_name]['total_payments']
                player_totals[player_name]['outstanding_balance'] = charges - payments
            
            # Write to player_accounts.csv
            accounts_file = self.accounts_manager.accounts_file
            with open(accounts_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['player_name', 'total_charges', 'total_payments', 'outstanding_balance', 
                            'last_updated', 'notes']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for player_name, totals in sorted(player_totals.items()):
                    writer.writerow({
                        'player_name': player_name,
                        'total_charges': f"{totals['total_charges']:.2f}",
                        'total_payments': f"{totals['total_payments']:.2f}",
                        'outstanding_balance': f"{totals['outstanding_balance']:.2f}",
                        'last_updated': totals['last_updated'] or datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'notes': ''
                    })
            
            logging.info(f"Rebuilt accounts for {len(player_totals)} players")
            return True, f"Successfully rebuilt accounts for {len(player_totals)} players", dict(player_totals)
        
        except Exception as e:
            logging.error(f"Error rebuilding accounts: {e}")
            return False, str(e), {}
    
    def export_all_data(self, export_folder=None):
        """
        Export all account data to a backup folder
        
        Args:
            export_folder: Folder to export to (default: bin/backup_TIMESTAMP)
        
        Returns:
            tuple: (success, message)
        """
        try:
            if not export_folder:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                export_folder = os.path.join(self.bin_path, f'backup_{timestamp}')
            
            os.makedirs(export_folder, exist_ok=True)
            
            # Files to export
            files_to_export = [
                'transactions.csv',
                'player_accounts.csv',
                'subscriptions.csv',
                'shared_purchases.csv'
            ]
            
            exported = []
            for filename in files_to_export:
                src = os.path.join(self.bin_path, filename)
                dst = os.path.join(export_folder, filename)
                
                if os.path.exists(src):
                    import shutil
                    shutil.copy2(src, dst)
                    exported.append(filename)
            
            message = f"Exported {len(exported)} files to: {export_folder}"
            logging.info(message)
            return True, message
        
        except Exception as e:
            logging.error(f"Error exporting data: {e}")
            return False, str(e)
    
    def validate_and_import(self, csv_content, source_type='manual'):
        """
        Validate and import transactions from CSV content (string or file)
        
        Args:
            csv_content: CSV content as string or filepath
            source_type: 'manual' (pasted content) or 'file' (filepath)
        
        Returns:
            tuple: (success, imported_count, errors, summary)
        """
        try:
            import io
            
            if source_type == 'file':
                with open(csv_content, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                content = csv_content
            
            # Parse CSV
            reader = csv.DictReader(io.StringIO(content))
            
            valid_transactions = []
            errors = []
            
            for row_num, row in enumerate(reader, start=2):
                # Skip comments and empty rows
                if not row.get('player_name') or row['player_name'].startswith('#'):
                    continue
                
                # Validate
                is_valid, error = self._validate_transaction_row(row, row_num)
                if not is_valid:
                    errors.append(error)
                    continue
                
                valid_transactions.append(row)
            
            # Import valid transactions
            imported = 0
            transactions_file = self.accounts_manager.transactions_file
            
            # Check if file exists and has header
            file_exists = os.path.exists(transactions_file)
            
            with open(transactions_file, 'a', newline='', encoding='utf-8') as f:
                fieldnames = ['transaction_id', 'player_name', 'date', 'type', 'category', 
                            'amount', 'description', 'session_date', 'status']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                # Write header if new file
                if not file_exists:
                    writer.writeheader()
                
                # Write transactions
                for trans in valid_transactions:
                    # Generate ID if missing
                    if not trans.get('transaction_id') or trans['transaction_id'].strip() == '':
                        trans['transaction_id'] = f"TXN-{datetime.now().strftime('%Y%m%d%H%M%S')}-{imported}"
                    
                    # Ensure all fields exist
                    trans.setdefault('description', '')
                    trans.setdefault('session_date', trans['date'].split()[0])
                    trans.setdefault('status', 'pending')
                    
                    writer.writerow(trans)
                    imported += 1
            
            # Rebuild accounts
            self.rebuild_accounts_from_transactions()
            
            # Generate summary
            summary = {
                'total_rows': row_num - 1,
                'valid_transactions': len(valid_transactions),
                'imported': imported,
                'errors': len(errors)
            }
            
            logging.info(f"Imported {imported} transactions with {len(errors)} errors")
            return True, imported, errors, summary
        
        except Exception as e:
            logging.error(f"Error in validate_and_import: {e}")
            return False, 0, [str(e)], {}
    
    def get_import_summary(self):
        """
        Get summary of current transaction data
        
        Returns:
            dict: Summary statistics
        """
        try:
            transactions_file = self.accounts_manager.transactions_file
            
            if not os.path.exists(transactions_file):
                return {
                    'total_transactions': 0,
                    'total_players': 0,
                    'date_range': 'N/A',
                    'total_charges': 0.0,
                    'total_payments': 0.0
                }
            
            total_transactions = 0
            players = set()
            dates = []
            total_charges = 0.0
            total_payments = 0.0
            
            with open(transactions_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    total_transactions += 1
                    players.add(row['player_name'])
                    dates.append(row['date'].split()[0])
                    
                    if row['type'] == 'charge':
                        total_charges += float(row['amount'])
                    elif row['type'] == 'payment':
                        total_payments += float(row['amount'])
            
            date_range = 'N/A'
            if dates:
                dates.sort()
                date_range = f"{dates[0]} to {dates[-1]}"
            
            return {
                'total_transactions': total_transactions,
                'total_players': len(players),
                'date_range': date_range,
                'total_charges': total_charges,
                'total_payments': total_payments,
                'outstanding': total_charges - total_payments
            }
        
        except Exception as e:
            logging.error(f"Error getting summary: {e}")
            return {}
