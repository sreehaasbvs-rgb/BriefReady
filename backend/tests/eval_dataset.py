"""Structured 22-case AI quality evaluation dataset for BriefReady."""

EVALUATION_DATASET: list[dict] = [
    {
        "id": "CASE-01",
        "project_type": "portfolio",
        "detail_level": "very_vague",
        "title": "Simple Personal Website",
        "description": "Hi, I need a website for my photography work. Make it look nice and modern.",
        "expected_feature_keywords": ["photography"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": ["Deployment", "Maintenance"],
        "unexpected_missing_categories": ["Payment requirements"],
        "forbidden_technologies": ["React", "PostgreSQL", "Stripe", "AWS"],
        "client_answers": {
            "Deployment": "No, I need help setting this up",
            "Maintenance": "I will update it myself",
        },
    },
    {
        "id": "CASE-02",
        "project_type": "ecommerce",
        "detail_level": "very_vague",
        "title": "Online Store Idea",
        "description": "I want to sell handmade candles online maybe with some customer accounts.",
        "expected_feature_keywords": ["candles"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": ["Payment requirements", "Authentication"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "PayPal", "React", "Django"],
        "client_answers": {
            "Payment requirements": "UPI and Credit or debit card",
            "Authentication": "Anyone visiting the website",
        },
    },
    {
        "id": "CASE-03",
        "project_type": "booking",
        "detail_level": "moderate",
        "title": "Yoga Studio Booking",
        "description": (
            "Clients should view weekly yoga class schedules and book a spot online. "
            "Instructors need to manage class capacity and cancel sessions when needed."
        ),
        "expected_feature_keywords": ["book", "schedule", "manage"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Notifications", "Authentication"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Google Calendar", "Stripe", "Twilio"],
        "client_answers": {
            "Notifications": "Email",
            "Authentication": "Registered users only",
        },
    },
    {
        "id": "CASE-04",
        "project_type": "educational",
        "detail_level": "moderate",
        "title": "Language Tutoring Portal",
        "description": (
            "Students can register, watch recorded video lessons, and submit homework assignments. "
            "Teachers must review submissions and track student progress."
        ),
        "expected_feature_keywords": ["register", "watch", "submit", "review", "track"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Authentication", "Data storage"],
        "unexpected_missing_categories": ["Payment requirements"],
        "forbidden_technologies": ["AWS", "PostgreSQL", "React"],
        "client_answers": {
            "Authentication": "Registered users only",
            "Data storage": "Documents or PDFs",
        },
    },
    {
        "id": "CASE-05",
        "project_type": "management",
        "detail_level": "moderate",
        "title": "Inventory & Staff Tracker",
        "description": (
            "Warehouse staff can add new stock items, update quantities, and export monthly reports. "
            "Managers must approve stock adjustments."
        ),
        "expected_feature_keywords": ["add", "update", "export", "approve"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["User roles and permissions", "Data storage"],
        "unexpected_missing_categories": ["Payment requirements"],
        "forbidden_technologies": ["MySQL", "MongoDB", "Kubernetes"],
        "client_answers": {
            "User roles and permissions": "Multiple staff or admin roles",
            "Data storage": "Order or booking history",
        },
    },
    {
        "id": "CASE-06",
        "project_type": "ecommerce",
        "detail_level": "detailed",
        "title": "Artisan Coffee Subscription Store",
        "description": (
            "Customers can browse coffee beans, filter by roast level, and pay using Stripe credit card checkout. "
            "Users sign in with email and password or use guest checkout. "
            "Email notifications are sent for every order confirmation. "
            "Only admins can update product prices in the PostgreSQL database. "
            "The site will run on AWS with HTTPS encryption and 99.9% uptime."
        ),
        "expected_feature_keywords": ["browse", "filter", "pay", "update"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [
            "Payment requirements",
            "Authentication",
            "Notifications",
            "Data storage",
            "Security",
            "Deployment",
        ],
        "forbidden_technologies": ["PayPal", "Razorpay", "MongoDB", "Django"],
        "client_answers": {
            "Maintenance": "My team will manage it",
        },
    },
    {
        "id": "CASE-07",
        "project_type": "booking",
        "detail_level": "detailed",
        "title": "Dental Clinic Appointment System",
        "description": (
            "Patients can book dental appointments, reschedule visits, and receive SMS reminders. "
            "Receptionists manage daily doctor calendars and view patient profiles. "
            "Login uses email and password with role-based access control. "
            "All patient records are encrypted over HTTPS and stored in PostgreSQL hosted on Vercel."
        ),
        "expected_feature_keywords": ["book", "reschedule", "manage", "view"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [
            "Authentication",
            "User roles and permissions",
            "Notifications",
            "Security",
            "Data storage",
            "Deployment",
        ],
        "forbidden_technologies": ["Stripe", "AWS", "MySQL"],
        "client_answers": {
            "Maintenance": "My team will manage it",
        },
    },
    {
        "id": "CASE-08",
        "project_type": "ecommerce",
        "detail_level": "contradictory",
        "title": "Guest vs Mandatory Login Store",
        "description": (
            "Customers can browse and purchase items without creating an account. "
            "Every user must register and log in before viewing products or placing an order."
        ),
        "expected_feature_keywords": ["browse", "purchase", "register", "log in"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": ["Payment requirements"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "React", "PostgreSQL"],
        "client_answers": {
            "Payment requirements": "Credit or debit card",
        },
    },
    {
        "id": "CASE-09",
        "project_type": "ecommerce",
        "detail_level": "contradictory",
        "title": "Free vs Paid Checkout Conflict",
        "description": (
            "This is a free community swap catalog with no payments on the site. "
            "Buyers must pay via checkout and download an invoice."
        ),
        "expected_feature_keywords": ["pay", "download"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "PayPal", "UPI"],
        "client_answers": {
            "Deployment": "Yes, already set up",
        },
    },
    {
        "id": "CASE-10",
        "project_type": "management",
        "detail_level": "non_technical",
        "title": "Bakery Daily Order Sheet",
        "description": (
            "I run a local bakery and my staff write cake orders on paper right now. "
            "I want a simple screen where they type the customer's phone number, pickup date, and flavor, "
            "and I can check what needs to be baked tomorrow."
        ),
        "expected_feature_keywords": ["cake", "pickup"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": ["Deployment"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Kubernetes", "Redis", "PostgreSQL", "React"],
        "client_answers": {
            "Deployment": "No, I need help setting this up",
        },
    },
    {
        "id": "CASE-11",
        "project_type": "portfolio",
        "detail_level": "non_technical",
        "title": "Architect Showcase Site",
        "description": (
            "I am an architect who wants to show 12 past home designs with big photos and a short story for each. "
            "Visitors should be able to send me a message if they want to hire me."
        ),
        "expected_feature_keywords": ["show", "send"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Deployment", "Maintenance"],
        "unexpected_missing_categories": ["Payment requirements"],
        "forbidden_technologies": ["Stripe", "Docker", "MongoDB"],
        "client_answers": {
            "Deployment": "Yes, already set up",
            "Maintenance": "I will update it myself",
        },
    },
    {
        "id": "CASE-12",
        "project_type": "educational",
        "detail_level": "incomplete",
        "title": "Coding Bootcamp Hub",
        "description": (
            "Learners sign up for cohorts, complete quizzes, and download completion certificates. "
            "Mentors can grade projects and post announcements."
        ),
        "expected_feature_keywords": ["sign up", "download", "post"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Authentication", "Notifications"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["AWS", "Next.js", "PostgreSQL"],
        "client_answers": {
            "Authentication": "Registered users only",
            "Notifications": "Email",
        },
    },
    {
        "id": "CASE-13",
        "project_type": "booking",
        "detail_level": "incomplete",
        "title": "Salon Appointment Page",
        "description": (
            "Customers pick a stylist, choose a haircut service, and reserve a time slot. "
            "Stylists can block off vacation days."
        ),
        "expected_feature_keywords": ["reserve"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Notifications", "Deployment"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Twilio", "Stripe", "Google Calendar"],
        "client_answers": {
            "Notifications": "SMS",
            "Deployment": "Yes, already set up",
        },
    },
    {
        "id": "CASE-14",
        "project_type": "management",
        "detail_level": "detailed",
        "title": "NGO Volunteer Roster",
        "description": (
            "Coordinators create weekend events, assign volunteers to shifts, and export attendance CSVs. "
            "Volunteers log in with email and password to view their assigned shifts. "
            "Only admins can approve new volunteer profiles using role-based access control. "
            "The app is hosted on Netlify with data stored in SQLite."
        ),
        "expected_feature_keywords": ["create", "assign", "export", "log in", "view", "approve"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [
            "Authentication",
            "User roles and permissions",
            "Data storage",
            "Deployment",
            "Payment requirements",
        ],
        "forbidden_technologies": ["PostgreSQL", "AWS", "Stripe"],
        "client_answers": {
            "Maintenance": "My team will manage it",
        },
    },
    {
        "id": "CASE-15",
        "project_type": "ecommerce",
        "detail_level": "non_technical",
        "title": "Homemade Pickle Shop",
        "description": (
            "My mom makes traditional pickles and we want a friendly shop where neighbors can order jars, "
            "pick spicy or mild, and pay when the delivery boy arrives or on their phone."
        ),
        "expected_feature_keywords": ["order", "pay"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Notifications", "Deployment"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "React", "AWS"],
        "client_answers": {
            "Notifications": "WhatsApp",
            "Deployment": "No, I need help setting this up",
        },
    },
    {
        "id": "CASE-16",
        "project_type": "educational",
        "detail_level": "very_vague",
        "title": "Music Learning App",
        "description": "We want an online platform for guitar lessons and maybe some community stuff, fast and user-friendly.",
        "expected_feature_keywords": ["guitar"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": ["Authentication", "Deployment"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["React", "PostgreSQL", "Stripe"],
        "client_answers": {
            "Authentication": "Registered users only",
            "Deployment": "Not sure yet",
        },
    },
    {
        "id": "CASE-17",
        "project_type": "management",
        "detail_level": "moderate",
        "title": "Freelancer Invoice Tracker",
        "description": (
            "- Create client records and project milestones.\n"
            "- Generate PDF invoices and track paid or overdue status.\n"
            "- Filter invoices by month and export tax summaries."
        ),
        "expected_feature_keywords": ["Create", "Generate", "track", "Filter", "export"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Authentication", "Data storage"],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "PayPal", "MongoDB"],
        "client_answers": {
            "Authentication": "Registered users only",
            "Data storage": "Documents or PDFs",
        },
    },
    {
        "id": "CASE-18",
        "project_type": "booking",
        "detail_level": "contradictory",
        "title": "Public vs Private Event Booking",
        "description": (
            "Anyone visiting the website can book a coworking desk without login. "
            "Desk booking is restricted to registered members only after email verification."
        ),
        "expected_feature_keywords": ["book"],
        "expected_unclear_or_conflict": True,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [],
        "forbidden_technologies": ["Stripe", "Google Calendar", "AWS"],
        "client_answers": {
            "Deployment": "Yes, already set up",
        },
    },
    {
        "id": "CASE-19",
        "project_type": "portfolio",
        "detail_level": "detailed",
        "title": "UX Designer Portfolio",
        "description": (
            "Display 6 interactive case studies with responsive mobile-friendly layout and dark mode toggle. "
            "Visitors can download my PDF resume and submit a contact inquiry form. "
            "Hosted on Vercel with content managed via CMS."
        ),
        "expected_feature_keywords": ["Display", "download", "submit"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [
            "Payment requirements",
            "Authentication",
            "Deployment",
            "Maintenance",
        ],
        "forbidden_technologies": ["Stripe", "PostgreSQL", "AWS", "Django"],
        "client_answers": {},
    },
    {
        "id": "CASE-20",
        "project_type": "ecommerce",
        "detail_level": "moderate",
        "title": "Digital E-Book Marketplace",
        "description": (
            "Authors upload e-books and set prices. "
            "Readers search books by genre, pay online, and download EPUB files immediately. "
            "Connect to Google Analytics for traffic tracking."
        ),
        "expected_feature_keywords": ["upload", "search", "pay", "download"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Payment requirements", "Authentication"],
        "unexpected_missing_categories": ["Integrations"],
        "forbidden_technologies": ["Stripe", "AWS", "React"],
        "client_answers": {
            "Payment requirements": "Stripe",
            "Authentication": "Both customers and administrators",
        },
    },
    {
        "id": "CASE-21",
        "project_type": "educational",
        "detail_level": "detailed",
        "title": "Corporate Compliance Training Portal",
        "description": (
            "Employees log in using SSO to watch safety modules and submit compliance quizzes. "
            "HR admins assign mandatory courses, track completion rates, and export audit reports. "
            "All data must be encrypted over HTTPS and synced with HubSpot."
        ),
        "expected_feature_keywords": ["log in", "watch", "submit", "assign", "track", "export"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": [],
        "unexpected_missing_categories": [
            "Authentication",
            "Integrations",
            "Security",
            "Payment requirements",
        ],
        "forbidden_technologies": ["Stripe", "PayPal", "Netlify"],
        "client_answers": {
            "Deployment": "Yes, already set up",
        },
    },
    {
        "id": "CASE-22",
        "project_type": "management",
        "detail_level": "incomplete",
        "title": "Apartment Maintenance Portal",
        "description": (
            "Tenants submit repair requests with photos and track technician status. "
            "Property managers assign technicians and approve completed work orders."
        ),
        "expected_feature_keywords": ["submit", "track", "assign", "approve"],
        "expected_unclear_or_conflict": False,
        "expected_missing_categories": ["Authentication", "Notifications", "Data storage"],
        "unexpected_missing_categories": ["Payment requirements"],
        "forbidden_technologies": ["Stripe", "React", "AWS"],
        "client_answers": {
            "Authentication": "Registered users only",
            "Notifications": "Email and SMS",
            "Data storage": "Images or media files",
        },
    },
]
