"""
Power Automate Flow - Print Voucher Range from Windows Application
This script automates printing a particular range of vouchers from a Windows application.
"""

import subprocess
import time
import pyautogui
import logging
from typing import Optional
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class VoucherPrintConfig:
    """Configuration for voucher printing flow"""
    application_name: str
    application_path: str
    voucher_start: int
    voucher_end: int
    printer_name: Optional[str] = None
    delay_between_actions: float = 1.0
    wait_for_app_timeout: int = 30


class VoucherPrintFlow:
    """Automates printing vouchers from a Windows application"""
    
    def __init__(self, config: VoucherPrintConfig):
        """Initialize the voucher print flow"""
        self.config = config
        self.process = None
        
        # Disable PyAutoGUI's fail-safe (move mouse to corner to stop)
        pyautogui.FAILSAFE = True
        
    def launch_application(self) -> bool:
        """
        Launch the Windows application
        
        Returns:
            bool: True if application launched successfully
        """
        try:
            logger.info(f"Launching application: {self.config.application_path}")
            self.process = subprocess.Popen(self.config.application_path)
            
            # Wait for application to open
            time.sleep(self.config.wait_for_app_timeout)
            logger.info(f"Application launched successfully (PID: {self.process.pid})")
            return True
            
        except FileNotFoundError:
            logger.error(f"Application not found: {self.config.application_path}")
            return False
        except Exception as e:
            logger.error(f"Error launching application: {str(e)}")
            return False
    
    def validate_range(self) -> bool:
        """
        Validate voucher range
        
        Returns:
            bool: True if range is valid
        """
        if self.config.voucher_start <= 0 or self.config.voucher_end <= 0:
            logger.error("Voucher numbers must be positive integers")
            return False
        
        if self.config.voucher_start > self.config.voucher_end:
            logger.error(
                f"Invalid range: Start ({self.config.voucher_start}) "
                f"cannot be greater than End ({self.config.voucher_end})"
            )
            return False
        
        logger.info(
            f"Voucher range validated: {self.config.voucher_start} - {self.config.voucher_end}"
        )
        return True
    
    def open_print_dialog(self) -> bool:
        """
        Open print dialog using Ctrl+P
        
        Returns:
            bool: True if dialog opened
        """
        try:
            logger.info("Opening print dialog...")
            pyautogui.hotkey('ctrl', 'p')
            time.sleep(self.config.delay_between_actions)
            logger.info("Print dialog opened")
            return True
        except Exception as e:
            logger.error(f"Error opening print dialog: {str(e)}")
            return False
    
    def enter_voucher_start(self) -> bool:
        """
        Enter the starting voucher number
        
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Entering start voucher: {self.config.voucher_start}")
            pyautogui.typewrite(str(self.config.voucher_start))
            time.sleep(self.config.delay_between_actions)
            return True
        except Exception as e:
            logger.error(f"Error entering start voucher: {str(e)}")
            return False
    
    def move_to_next_field(self) -> bool:
        """
        Move to next input field using Tab
        
        Returns:
            bool: True if successful
        """
        try:
            logger.info("Moving to next field...")
            pyautogui.press('tab')
            time.sleep(self.config.delay_between_actions * 0.5)
            return True
        except Exception as e:
            logger.error(f"Error moving to next field: {str(e)}")
            return False
    
    def enter_voucher_end(self) -> bool:
        """
        Enter the ending voucher number
        
        Returns:
            bool: True if successful
        """
        try:
            logger.info(f"Entering end voucher: {self.config.voucher_end}")
            pyautogui.typewrite(str(self.config.voucher_end))
            time.sleep(self.config.delay_between_actions)
            return True
        except Exception as e:
            logger.error(f"Error entering end voucher: {str(e)}")
            return False
    
    def set_printer(self) -> bool:
        """
        Set the printer if specified
        
        Returns:
            bool: True if successful or no printer specified
        """
        if not self.config.printer_name:
            logger.info("No specific printer specified, using default")
            return True
        
        try:
            logger.info(f"Setting printer to: {self.config.printer_name}")
            # This would depend on your application's UI
            # You may need to adjust based on how your app handles printer selection
            pyautogui.press('tab')
            time.sleep(self.config.delay_between_actions * 0.5)
            
            # Clear any existing text and enter printer name
            pyautogui.hotkey('ctrl', 'a')
            pyautogui.typewrite(self.config.printer_name)
            time.sleep(self.config.delay_between_actions)
            
            logger.info(f"Printer set to: {self.config.printer_name}")
            return True
        except Exception as e:
            logger.error(f"Error setting printer: {str(e)}")
            return False
    
    def submit_print_job(self) -> bool:
        """
        Submit the print job by pressing Enter
        
        Returns:
            bool: True if successful
        """
        try:
            logger.info("Submitting print job...")
            pyautogui.press('enter')
            time.sleep(self.config.delay_between_actions)
            logger.info("Print job submitted")
            return True
        except Exception as e:
            logger.error(f"Error submitting print job: {str(e)}")
            return False
    
    def close_application(self) -> bool:
        """
        Close the application
        
        Returns:
            bool: True if successful
        """
        try:
            if self.process:
                logger.info("Closing application...")
                self.process.terminate()
                self.process.wait(timeout=5)
                logger.info("Application closed")
                return True
        except Exception as e:
            logger.error(f"Error closing application: {str(e)}")
            # Force kill if terminate doesn't work
            try:
                self.process.kill()
                logger.info("Application force killed")
                return True
            except:
                return False
        
        return False
    
    def run(self) -> bool:
        """
        Execute the complete voucher printing flow
        
        Returns:
            bool: True if flow completed successfully
        """
        logger.info("=" * 60)
        logger.info("Starting Voucher Print Flow")
        logger.info("=" * 60)
        
        # Validate range
        if not self.validate_range():
            return False
        
        # Launch application
        if not self.launch_application():
            return False
        
        # Open print dialog
        if not self.open_print_dialog():
            self.close_application()
            return False
        
        # Enter voucher range
        if not self.enter_voucher_start():
            self.close_application()
            return False
        
        if not self.move_to_next_field():
            self.close_application()
            return False
        
        if not self.enter_voucher_end():
            self.close_application()
            return False
        
        # Set printer if specified
        if not self.set_printer():
            self.close_application()
            return False
        
        # Submit print job
        if not self.submit_print_job():
            self.close_application()
            return False
        
        # Wait a bit for print job to process
        time.sleep(2)
        
        # Close application
        self.close_application()
        
        logger.info("=" * 60)
        logger.info(f"✓ Successfully printed vouchers {self.config.voucher_start} to {self.config.voucher_end}")
        logger.info("=" * 60)
        
        return True


def main():
    """Main entry point"""
    
    # Configuration example
    config = VoucherPrintConfig(
        application_name="VoucherApp",
        application_path=r"C:\Program Files\VoucherApp\VoucherApp.exe",  # Update this path
        voucher_start=1001,
        voucher_end=1050,
        printer_name="OfficeNetworkPrinter",  # Optional: set to None for default printer
        delay_between_actions=1.5
    )
    
    # Create and run the flow
    flow = VoucherPrintFlow(config)
    success = flow.run()
    
    if success:
        print("\n✓ Flow executed successfully!")
    else:
        print("\n✗ Flow execution failed. Check logs for details.")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
