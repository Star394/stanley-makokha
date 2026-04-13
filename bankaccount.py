from datetime import datetime
from typing import List, Tuple


class BankAccount:
    """
    A bank account management system with balance tracking, 
    transaction history, and validation rules.
    """
    
    # Class variable for overdraft protection cost
    OVERDRAFT_FEE = 35.0
    
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        """
        Initialize a bank account.
        
        Args:
            account_number: Unique account identifier (cannot be changed)
            account_holder: Name of the account holder
            initial_balance: Initial account balance (default: 0.0)
        """
        self._account_number = account_number
        self._account_holder = account_holder
        self._balance = initial_balance if initial_balance >= 0 else 0.0
        self._transaction_history: List[Tuple[str, float, float, str]] = []
        
        # Record initial balance if not zero
        if initial_balance > 0:
            self._transaction_history.append(
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
                 initial_balance, self._balance, "Initial deposit")
            )
    
    @property
    def account_number(self) -> str:
        """Get account number (read-only)."""
        return self._account_number
    
    @property
    def balance(self) -> float:
        """Get current balance (read-only)."""
        return self._balance
    
    @property
    def account_holder(self) -> str:
        """Get account holder name."""
        return self._account_holder
    
    def deposit(self, amount: float, description: str = "Deposit") -> bool:
        """
        Deposit money into the account.
        
        Args:
            amount: Amount to deposit
            description: Transaction description
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        
        self._balance += amount
        self._transaction_history.append(
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
             amount, self._balance, description)
        )
        return True
    
    def withdraw(self, amount: float, description: str = "Withdrawal") -> bool:
        """
        Withdraw money from the account.
        
        Args:
            amount: Amount to withdraw
            description: Transaction description
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            ValueError: If amount is negative, zero, or exceeds balance
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        
        if amount > self._balance:
            raise ValueError(f"Insufficient funds. Balance: ${self._balance:.2f}, "
                           f"Requested: ${amount:.2f}")
        
        self._balance -= amount
        self._transaction_history.append(
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
             -amount, self._balance, description)
        )
        return True
    
    def get_balance(self) -> float:
        """Get the current account balance."""
        return self._balance
    
    def apply_overdraft_protection(self, amount_needed: float) -> bool:
        """
        Apply overdraft protection with associated fee.
        
        Args:
            amount_needed: Total amount needed (including fee)
            
        Returns:
            True if overdraft protection applied, False otherwise
        """
        overdraft_amount = amount_needed - self._balance
        
        if overdraft_amount <= 0:
            return False
        
        total_cost = overdraft_amount + self.OVERDRAFT_FEE
        self._balance -= total_cost
        
        self._transaction_history.append(
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
             -total_cost, self._balance, 
             f"Overdraft protection (${overdraft_amount:.2f} + ${self.OVERDRAFT_FEE:.2f} fee)")
        )
        return True
    
    def calculate_interest(self, annual_rate: float, days: int = 365) -> float:
        """
        Calculate interest earned on the current balance.
        
        Args:
            annual_rate: Annual interest rate (as percentage, e.g., 2.5 for 2.5%)
            days: Number of days for interest calculation (default: 365)
            
        Returns:
            Interest amount calculated
        """
        interest = (self._balance * annual_rate / 100) * (days / 365)
        return round(interest, 2)
    
    def apply_interest(self, annual_rate: float, days: int = 365) -> float:
        """
        Apply interest to the account and update balance.
        
        Args:
            annual_rate: Annual interest rate (as percentage)
            days: Number of days for interest calculation
            
        Returns:
            Interest amount applied
        """
        interest = self.calculate_interest(annual_rate, days)
        if interest > 0:
            self._balance += interest
            self._transaction_history.append(
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
                 interest, self._balance, 
                 f"Interest earned ({annual_rate}% APR)")
            )
        return interest
    
    def get_transaction_history(self) -> List[Tuple[str, float, float, str]]:
        """
        Get the transaction history.
        
        Returns:
            List of tuples (timestamp, amount, new_balance, description)
        """
        return self._transaction_history.copy()
    
    def print_statement(self) -> None:
        """Print a formatted account statement."""
        print("\n" + "="*60)
        print(f"ACCOUNT STATEMENT")
        print("="*60)
        print(f"Account Number: {self._account_number}")
        print(f"Account Holder: {self._account_holder}")
        print(f"Current Balance: ${self._balance:.2f}")
        print("\nTransaction History:")
        print("-"*60)
        print(f"{'Date/Time':<20} {'Amount':<12} {'Balance':<12} {'Description':<16}")
        print("-"*60)
        
        for timestamp, amount, balance, desc in self._transaction_history:
            sign = "+" if amount >= 0 else ""
            print(f"{timestamp:<20} {sign}${amount:<11.2f} ${balance:<11.2f} {desc:<16}")
        
        print("="*60 + "\n")


class SavingsAccount(BankAccount):
    """
    A savings account subclass with interest and minimum balance features.
    """
    
    MINIMUM_BALANCE = 500.0
    DEFAULT_INTEREST_RATE = 3.5  # Annual percentage rate
    
    def __init__(self, account_number: str, account_holder: str, 
                 initial_balance: float = 0.0, interest_rate: float = DEFAULT_INTEREST_RATE):
        """
        Initialize a savings account.
        
        Args:
            account_number: Unique account identifier
            account_holder: Name of the account holder
            initial_balance: Initial account balance
            interest_rate: Annual interest rate (default: 3.5%)
        """
        super().__init__(account_number, account_holder, initial_balance)
        self._interest_rate = interest_rate
        self._last_interest_applied = datetime.now()
    
    @property
    def interest_rate(self) -> float:
        """Get the interest rate."""
        return self._interest_rate
    
    @interest_rate.setter
    def interest_rate(self, rate: float) -> None:
        """
        Set a new interest rate.
        
        Args:
            rate: New annual interest rate
        """
        if rate < 0:
            raise ValueError("Interest rate cannot be negative.")
        self._interest_rate = rate
    
    def withdraw(self, amount: float, description: str = "Withdrawal") -> bool:
        """
        Withdraw from savings account with minimum balance check.
        
        Args:
            amount: Amount to withdraw
            description: Transaction description
            
        Returns:
            True if successful
            
        Raises:
            ValueError: If withdrawal would violate minimum balance requirement
        """
        if self._balance - amount < self.MINIMUM_BALANCE:
            raise ValueError(f"Cannot withdraw. Minimum balance of ${self.MINIMUM_BALANCE:.2f} required. "
                           f"Remaining after withdrawal: ${self._balance - amount:.2f}")
        
        return super().withdraw(amount, description)
    
    def apply_monthly_interest(self) -> float:
        """
        Apply monthly interest (interest_rate / 12).
        
        Returns:
            Interest amount applied
        """
        monthly_rate = self._interest_rate / 12
        interest = self.apply_interest(monthly_rate * 12, 30)
        self._last_interest_applied = datetime.now()
        return interest
    
    def get_account_info(self) -> dict:
        """
        Get comprehensive savings account information.
        
        Returns:
            Dictionary with account details
        """
        return {
            "account_number": self._account_number,
            "account_holder": self._account_holder,
            "balance": self._balance,
            "interest_rate": self._interest_rate,
            "minimum_balance": self.MINIMUM_BALANCE,
            "transaction_count": len(self._transaction_history)
        }


# ============================================================================
# DEMONSTRATION / TESTING
# ============================================================================

if __name__ == "__main__":
    # Create a regular bank account
    print("\n--- REGULAR BANK ACCOUNT ---")
    account1 = BankAccount("ACC001", "John Doe", 1000.0)
    
    print(f"Account Number: {account1.account_number}")
    print(f"Account Holder: {account1.account_holder}")
    print(f"Initial Balance: ${account1.get_balance():.2f}")
    
    # Perform transactions
    account1.deposit(500, "Salary deposit")
    account1.withdraw(200, "ATM withdrawal")
    
    # Calculate and apply interest
    interest = account1.calculate_interest(annual_rate=2.5)
    print(f"\nInterest earned (2.5% APR): ${interest:.2f}")
    account1.apply_interest(2.5)
    
    account1.print_statement()
    
    # Create a savings account
    print("\n--- SAVINGS ACCOUNT ---")
    savings = SavingsAccount("SAV001", "Jane Smith", 5000.0, interest_rate=3.5)
    
    print(f"Account Number: {savings.account_number}")
    print(f"Account Holder: {savings.account_holder}")
    print(f"Interest Rate: {savings.interest_rate}%")
    print(f"Initial Balance: ${savings.get_balance():.2f}")
    
    # Perform savings transactions
    savings.deposit(1000, "Savings deposit")
    savings.withdraw(500, "Planned withdrawal")
    
    # Apply monthly interest
    monthly_interest = savings.apply_monthly_interest()
    print(f"\nMonthly interest applied: ${monthly_interest:.2f}")
    
    # Get account info
    info = savings.get_account_info()
    print(f"\nAccount Info: {info}")
    
    savings.print_statement()
    
    # Test validation
    print("\n--- VALIDATION TESTS ---")
    try:
        account1.deposit(-100)
    except ValueError as e:
        print(f"Validation error (negative deposit): {e}")
    
    try:
        account1.withdraw(10000)
    except ValueError as e:
        print(f"Validation error (exceeds balance): {e}")
    
    try:
        savings.withdraw(4600)  # Would violate minimum balance
    except ValueError as e:
        print(f"Validation error (minimum balance): {e}")