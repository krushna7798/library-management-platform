import threading


class Database:
    """Thread-safe in-memory database store for Enterprise Smart Library."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Database, cls).__new__(cls)
                cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        self.users = {}
        self.books = {}
        self.loans = []
        self._seed_initial_data()

    def _seed_initial_data(self):
        # Seed default test users
        self.users["U101"] = {
            "user_id": "U101",
            "name": "Alice Johnson",
            "email": "alice@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U102"] = {
            "user_id": "U102",
            "name": "Dr. Robert Smith",
            "email": "robert.smith@university.edu",
            "role": "Faculty",
            "active_loans": 0,
        }
        self.users["U103"] = {
            "user_id": "U103",
            "name": "Aarav Sharma",
            "email": "aarav.sharma@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U104"] = {
            "user_id": "U104",
            "name": "Priya Patel",
            "email": "priya.patel@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U105"] = {
            "user_id": "U105",
            "name": "Prof. Rajesh Iyer",
            "email": "rajesh.iyer@university.edu",
            "role": "Faculty",
            "active_loans": 0,
        }
        self.users["U106"] = {
            "user_id": "U106",
            "name": "Ananya Deshmukh",
            "email": "ananya.deshmukh@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U107"] = {
            "user_id": "U107",
            "name": "Rohan Kulkarni",
            "email": "rohan.kulkarni@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U108"] = {
            "user_id": "U108",
            "name": "Dr. Meera Nair",
            "email": "meera.nair@university.edu",
            "role": "Faculty",
            "active_loans": 0,
        }
        self.users["U109"] = {
            "user_id": "U109",
            "name": "Vikram Singh",
            "email": "vikram.singh@university.edu",
            "role": "Student",
            "active_loans": 0,
        }
        self.users["U110"] = {
            "user_id": "U110",
            "name": "Sneha Joshi",
            "email": "sneha.joshi@university.edu",
            "role": "Student",
            "active_loans": 0,
        }

        # Seed default book catalog
        self.books["B001"] = {
            "book_id": "B001",
            "title": "Cloud Native DevOps Architecture",
            "author": "Linus Torvalds",
            "isbn": "978-0134685991",
            "total_copies": 5,
            "available_copies": 5,
        }
        self.books["B002"] = {
            "book_id": "B002",
            "title": "Continuous Delivery Principles",
            "author": "Jez Humble & David Farley",
            "isbn": "978-0321601919",
            "total_copies": 3,
            "available_copies": 3,
        }
        self.books["B003"] = {
            "book_id": "B003",
            "title": "Data Structures and Algorithms in Python",
            "author": "Narasimha Karumanchi",
            "isbn": "978-8193245279",
            "total_copies": 6,
            "available_copies": 6,
        }
        self.books["B004"] = {
            "book_id": "B004",
            "title": "Database System Concepts & Practice",
            "author": "Dr. Arvind Verma",
            "isbn": "978-8120351479",
            "total_copies": 4,
            "available_copies": 4,
        }
        self.books["B005"] = {
            "book_id": "B005",
            "title": "Operating Systems & Linux Internals",
            "author": "Siddharth Rao",
            "isbn": "978-9352135042",
            "total_copies": 5,
            "available_copies": 5,
        }
        self.books["B006"] = {
            "book_id": "B006",
            "title": "Microservices with Python & Flask",
            "author": "Kavita Menon",
            "isbn": "978-9355421081",
            "total_copies": 3,
            "available_copies": 3,
        }
        self.books["B007"] = {
            "book_id": "B007",
            "title": "Computer Networks: Theory to Practice",
            "author": "Dr. Suresh Subramanian",
            "isbn": "978-8131771389",
            "total_copies": 4,
            "available_copies": 4,
        }
        self.books["B008"] = {
            "book_id": "B008",
            "title": "Introduction to Machine Learning",
            "author": "Nandini Chatterjee",
            "isbn": "978-9389845129",
            "total_copies": 5,
            "available_copies": 5,
        }

    def reset(self):
        """Helper to restore state during unit testing teardowns."""
        with self._lock:
            self.users.clear()
            self.books.clear()
            self.loans.clear()
            self._seed_initial_data()


db = Database()
