"""
Dataset Generator for AI Community Support Navigator.
Generates 500 realistic community organizations across 10 US cities.
"""

import json
import random
import os

random.seed(42)

# ============================================================
# CITY DATA
# ============================================================
CITIES = [
    {"city": "New York", "state": "NY", "lat": 40.7128, "lon": -74.0060,
     "streets": ["Broadway", "5th Avenue", "Madison Avenue", "Lexington Ave", "Park Avenue",
                 "Amsterdam Ave", "Columbus Ave", "West End Ave", "Riverside Drive", "Central Park West"],
     "zip_prefix": "100"},
    {"city": "Los Angeles", "state": "CA", "lat": 34.0522, "lon": -118.2437,
     "streets": ["Wilshire Blvd", "Sunset Blvd", "Hollywood Blvd", "Santa Monica Blvd", "Venice Blvd",
                 "Figueroa St", "Olympic Blvd", "Pico Blvd", "La Brea Ave", "Western Ave"],
     "zip_prefix": "900"},
    {"city": "Chicago", "state": "IL", "lat": 41.8781, "lon": -87.6298,
     "streets": ["Michigan Ave", "State Street", "Clark Street", "Halsted Street", "Ashland Ave",
                 "Western Ave", "Pulaski Road", "Cicero Ave", "Damen Ave", "Milwaukee Ave"],
     "zip_prefix": "606"},
    {"city": "Houston", "state": "TX", "lat": 29.7604, "lon": -95.3698,
     "streets": ["Main Street", "Westheimer Road", "Richmond Ave", "Kirby Drive", "Montrose Blvd",
                 "Shepherd Drive", "Washington Ave", "Heights Blvd", "Fannin Street", "Travis Street"],
     "zip_prefix": "770"},
    {"city": "Phoenix", "state": "AZ", "lat": 33.4484, "lon": -112.0740,
     "streets": ["Central Ave", "Camelback Road", "Indian School Road", "Thomas Road", "McDowell Road",
                 "Van Buren Street", "Washington Street", "Jefferson Street", "Buckeye Road", "Baseline Road"],
     "zip_prefix": "850"},
    {"city": "Philadelphia", "state": "PA", "lat": 39.9526, "lon": -75.1652,
     "streets": ["Market Street", "Broad Street", "Chestnut Street", "Walnut Street", "Arch Street",
                 "Spring Garden St", "Girard Ave", "Lancaster Ave", "Baltimore Ave", "Germantown Ave"],
     "zip_prefix": "191"},
    {"city": "San Antonio", "state": "TX", "lat": 29.4241, "lon": -98.4936,
     "streets": ["Broadway Street", "Commerce Street", "Houston Street", "Market Street", "Alamo Street",
                 "St. Mary's Street", "Navarro Street", "Flores Street", "Soledad Street", "Main Avenue"],
     "zip_prefix": "782"},
    {"city": "San Diego", "state": "CA", "lat": 32.7157, "lon": -117.1611,
     "streets": ["Broadway", "Market Street", "Harbor Drive", "University Ave", "El Cajon Blvd",
                 "India Street", "Kettner Blvd", "Pacific Highway", "Laurel Street", "Grape Street"],
     "zip_prefix": "921"},
    {"city": "Dallas", "state": "TX", "lat": 32.7767, "lon": -96.7970,
     "streets": ["Main Street", "Commerce Street", "Elm Street", "Ross Avenue", "McKinney Ave",
                 "Cedar Springs Road", "Greenville Ave", "Gaston Ave", "Live Oak Street", "Canton Street"],
     "zip_prefix": "752"},
    {"city": "San Jose", "state": "CA", "lat": 37.3382, "lon": -121.8863,
     "streets": ["First Street", "Santa Clara Street", "San Carlos Street", "San Fernando Street", "Market Street",
                 "Almaden Blvd", "Park Avenue", "Meridian Ave", "Lincoln Ave", "The Alameda"],
     "zip_prefix": "951"},
]

# ============================================================
# CATEGORY DATA
# ============================================================

CATEGORIES = {
    "Food Bank": {
        "name_templates": [
            "{city} Community Food Bank", "{city} Harvest Food Pantry",
            "Feeding Families of {city}", "{city} Meals on Wheels Center",
            "Nourish {city} Food Distribution"
        ],
        "services": [
            ["Grocery distribution", "Emergency food boxes", "Nutrition education"],
            ["Weekly food pantry", "SNAP application assistance", "Cooking classes"],
            ["Daily meal service", "Food delivery for homebound", "Holiday food baskets"],
            ["Fresh produce distribution", "Baby formula and diapers", "Pet food assistance"],
            ["Mobile food pantry", "Community garden access", "Dietary consultation"],
        ],
        "eligibility": [
            "Open to all community members",
            "Income below 200% federal poverty level",
            "Residents of the service area with valid ID",
            "No requirements - walk-ins welcome",
            "Families with children under 18",
        ],
        "tags": ["food", "nutrition", "hunger", "meals", "groceries", "pantry", "emergency food"],
    },
    "Shelter": {
        "name_templates": [
            "{city} Hope Shelter", "{city} Safe Haven Center",
            "New Beginnings Shelter {city}", "{city} Emergency Housing Initiative",
            "Compass House {city}"
        ],
        "services": [
            ["Emergency overnight shelter", "Case management", "Job readiness programs"],
            ["Transitional housing", "Life skills training", "Substance abuse counseling"],
            ["Family shelter units", "Childcare services", "Housing navigation"],
            ["Winter emergency shelter", "Mental health support", "Mail and phone services"],
            ["Women's shelter", "Safety planning", "Legal advocacy"],
        ],
        "eligibility": [
            "Adults experiencing homelessness",
            "Families with children in housing crisis",
            "Individuals fleeing domestic violence",
            "Veterans experiencing homelessness",
            "Youth ages 18-24 without stable housing",
        ],
        "tags": ["shelter", "housing", "homeless", "emergency", "beds", "transitional", "safe haven"],
    },
    "Mental Health": {
        "name_templates": [
            "{city} Behavioral Health Center", "{city} Counseling & Wellness",
            "MindBridge {city}", "{city} Community Mental Health",
            "Serenity Wellness Center {city}"
        ],
        "services": [
            ["Individual therapy", "Group counseling", "Psychiatric evaluation"],
            ["Crisis intervention", "Suicide prevention hotline", "Trauma therapy"],
            ["Family counseling", "Child psychology", "ADHD assessment"],
            ["Substance abuse treatment", "Dual diagnosis program", "Recovery support"],
            ["Stress management workshops", "Mindfulness programs", "Peer support groups"],
        ],
        "eligibility": [
            "All ages - sliding scale fees available",
            "Medicaid and uninsured patients accepted",
            "Adults 18+ with mental health concerns",
            "Children and adolescents with referral",
            "Veterans and active military personnel",
        ],
        "tags": ["mental health", "counseling", "therapy", "crisis", "wellness", "depression", "anxiety"],
    },
    "Legal Aid": {
        "name_templates": [
            "{city} Legal Aid Society", "{city} Pro Bono Legal Center",
            "Justice For All {city}", "{city} Community Law Office",
            "Equal Justice Center {city}"
        ],
        "services": [
            ["Tenant rights counseling", "Eviction defense", "Housing discrimination cases"],
            ["Immigration legal services", "Asylum applications", "DACA renewals"],
            ["Family law assistance", "Custody disputes", "Domestic violence orders"],
            ["Consumer protection", "Debt relief counseling", "Bankruptcy guidance"],
            ["Expungement assistance", "Public benefits appeals", "Workers rights"],
        ],
        "eligibility": [
            "Income below 125% federal poverty level",
            "Residents of the county with civil legal needs",
            "Immigrants and refugees regardless of status",
            "Seniors age 60+ with legal concerns",
            "Domestic violence survivors",
        ],
        "tags": ["legal", "law", "attorney", "rights", "court", "justice", "advocacy"],
    },
    "Employment": {
        "name_templates": [
            "{city} Workforce Development Center", "{city} Career Pathways",
            "JobLink {city}", "{city} Employment Solutions",
            "WorkForce One {city}"
        ],
        "services": [
            ["Resume writing workshops", "Interview preparation", "Job placement assistance"],
            ["Vocational training", "Certification programs", "Apprenticeships"],
            ["Career counseling", "Skills assessment", "Job fairs"],
            ["Computer literacy classes", "ESL for the workplace", "Financial literacy"],
            ["Entrepreneurship training", "Small business mentoring", "Microloans"],
        ],
        "eligibility": [
            "Unemployed or underemployed adults",
            "Dislocated workers and laid-off employees",
            "Youth ages 16-24 seeking first employment",
            "Formerly incarcerated individuals",
            "Veterans transitioning to civilian careers",
        ],
        "tags": ["jobs", "employment", "career", "training", "workforce", "resume", "skills"],
    },
    "Disaster Relief": {
        "name_templates": [
            "{city} Disaster Response Team", "{city} Emergency Relief Center",
            "Community Resilience {city}", "{city} Crisis Recovery Network",
            "Disaster Aid {city}"
        ],
        "services": [
            ["Emergency supply distribution", "Temporary shelter", "Damage assessment"],
            ["Disaster case management", "FEMA application help", "Insurance claim support"],
            ["Debris cleanup assistance", "Home repair volunteers", "Rebuild coordination"],
            ["Emotional support post-disaster", "Community recovery planning", "Preparedness training"],
            ["Emergency communication services", "Pet rescue and sheltering", "Medical triage"],
        ],
        "eligibility": [
            "All individuals affected by declared disasters",
            "Homeowners and renters with disaster damage",
            "Small business owners in disaster areas",
            "Seniors and disabled individuals needing evacuation help",
            "Families displaced by natural disasters",
        ],
        "tags": ["disaster", "emergency", "relief", "recovery", "crisis", "preparedness", "FEMA"],
    },
    "Senior Support": {
        "name_templates": [
            "{city} Senior Resource Center", "{city} Area Agency on Aging",
            "Golden Years {city}", "{city} Elder Care Services",
            "Senior Companions {city}"
        ],
        "services": [
            ["Meals on Wheels delivery", "Transportation assistance", "Social activities"],
            ["Medicare counseling", "Prescription assistance", "Health screenings"],
            ["Caregiver support groups", "Respite care", "Home modification"],
            ["Fall prevention classes", "Technology training", "Companionship visits"],
            ["Benefits enrollment", "Elder abuse prevention", "Legal document assistance"],
        ],
        "eligibility": [
            "Adults age 60 and older",
            "Seniors living independently who need support",
            "Caregivers of elderly family members",
            "Low-income seniors needing benefits assistance",
            "Homebound seniors requiring meal delivery",
        ],
        "tags": ["senior", "elderly", "aging", "older adults", "retirement", "caregiving", "medicare"],
    },
    "Youth Programs": {
        "name_templates": [
            "{city} Youth Development Center", "{city} Boys & Girls Alliance",
            "Young Leaders of {city}", "{city} Teen Resource Hub",
            "Future Builders {city}"
        ],
        "services": [
            ["After-school tutoring", "STEM programs", "College preparation"],
            ["Youth mentoring", "Leadership development", "Community service projects"],
            ["Sports and recreation", "Arts and music programs", "Summer camps"],
            ["Teen counseling", "Anti-bullying programs", "Life skills workshops"],
            ["GED preparation", "Financial literacy for teens", "Career exploration"],
        ],
        "eligibility": [
            "Youth ages 6-18",
            "At-risk teens ages 13-19",
            "Students from low-income families",
            "First-generation college-bound students",
            "Youth in foster care or juvenile justice system",
        ],
        "tags": ["youth", "teens", "children", "education", "mentoring", "after-school", "tutoring"],
    },
    "Financial Assistance": {
        "name_templates": [
            "{city} Financial Empowerment Center", "{city} Community Action Agency",
            "Economic Hope {city}", "{city} Financial Wellness Hub",
            "Prosperity Partners {city}"
        ],
        "services": [
            ["Rent and utility assistance", "Emergency financial aid", "Budget counseling"],
            ["Tax preparation (VITA)", "Earned Income Credit help", "Financial coaching"],
            ["Savings programs (IDA)", "Credit repair counseling", "Debt management"],
            ["Benefits screening", "Public assistance applications", "Insurance navigation"],
            ["Foreclosure prevention", "Homebuyer education", "Student loan guidance"],
        ],
        "eligibility": [
            "Individuals below 200% federal poverty level",
            "Families facing financial hardship",
            "Low-to-moderate income households",
            "Individuals with tax filing needs earning under $60,000",
            "First-time homebuyers needing education",
        ],
        "tags": ["financial", "money", "rent", "utilities", "budget", "assistance", "aid"],
    },
    "Blood Donation": {
        "name_templates": [
            "{city} Blood Services Center", "{city} Community Blood Bank",
            "LifeStream {city}", "{city} Blood Donation Hub",
            "Vital Blood Center {city}"
        ],
        "services": [
            ["Whole blood donation", "Platelet donation", "Blood type testing"],
            ["Blood drives coordination", "Corporate donation programs", "Mobile blood units"],
            ["Plasma donation", "Double red cell donation", "Autologous donation"],
            ["Bone marrow registry", "Cord blood banking", "Health screening with donation"],
            ["Community blood drives", "Student blood drive programs", "Emergency blood supply"],
        ],
        "eligibility": [
            "Healthy adults ages 17+ weighing at least 110 lbs",
            "Adults 18+ meeting health screening criteria",
            "Regular donors on 56-day donation cycle",
            "All eligible donors during blood emergencies",
            "Community members interested in saving lives",
        ],
        "tags": ["blood", "donation", "plasma", "platelets", "transfusion", "blood drive", "donor"],
    },
}

OPENING_HOURS = [
    "Monday-Friday: 8:00 AM - 5:00 PM",
    "Monday-Friday: 9:00 AM - 6:00 PM",
    "Monday-Saturday: 8:00 AM - 4:00 PM",
    "Monday-Friday: 7:00 AM - 7:00 PM",
    "Monday-Friday: 8:30 AM - 5:30 PM; Saturday: 9:00 AM - 1:00 PM",
    "Monday-Thursday: 9:00 AM - 8:00 PM; Friday: 9:00 AM - 5:00 PM",
    "Monday-Friday: 10:00 AM - 6:00 PM; Saturday: 10:00 AM - 2:00 PM",
    "24/7 Emergency Services Available",
    "Tuesday-Saturday: 9:00 AM - 5:00 PM",
    "Monday-Friday: 8:00 AM - 6:00 PM; Saturday-Sunday: 9:00 AM - 3:00 PM",
]

LANGUAGES = [
    ["English"],
    ["English", "Spanish"],
    ["English", "Spanish", "Mandarin"],
    ["English", "Spanish", "Vietnamese"],
    ["English", "Spanish", "Arabic"],
    ["English", "Spanish", "Korean"],
    ["English", "Spanish", "Tagalog"],
    ["English", "Spanish", "French", "Creole"],
    ["English", "Mandarin", "Cantonese"],
    ["English", "Spanish", "Portuguese"],
]

ACCESSIBILITY = [
    ["Wheelchair accessible", "Elevator available"],
    ["ADA compliant", "Accessible parking", "Wheelchair ramp"],
    ["Wheelchair accessible", "Sign language interpreter available"],
    ["ADA compliant", "Service animals welcome", "Accessible restrooms"],
    ["Wheelchair accessible", "Braille signage", "Hearing loop"],
]

DESCRIPTIONS = {
    "Food Bank": [
        "Dedicated to fighting hunger in {city} by providing nutritious food to families and individuals in need. Our network of volunteers ensures no one goes hungry.",
        "A community-driven food pantry serving {city} residents with dignity and respect. We offer fresh produce, canned goods, and prepared meals to those facing food insecurity.",
        "Committed to nourishing our {city} community through comprehensive food assistance programs including meal delivery, pantry services, and nutrition education.",
        "Serving the {city} area with emergency food relief and ongoing food security programs. We partner with local farms and businesses to provide fresh, healthy food options.",
        "A vital resource for {city} families struggling with food insecurity. We provide weekly grocery distributions, holiday meals, and connect families with additional support services.",
    ],
    "Shelter": [
        "Providing safe, temporary housing and comprehensive support services to individuals and families experiencing homelessness in {city}.",
        "A safe haven in {city} for those in housing crisis. We offer emergency shelter, case management, and pathways to permanent housing solutions.",
        "Serving {city}'s most vulnerable populations with emergency shelter, transitional housing, and the support needed to rebuild stable lives.",
        "Offering hope and a fresh start to {city} residents facing homelessness. Our programs include shelter, employment assistance, and life skills training.",
        "A comprehensive shelter facility in {city} providing emergency housing, meals, and wraparound services to help individuals regain self-sufficiency.",
    ],
    "Mental Health": [
        "Providing accessible, compassionate mental health care to the {city} community. Our licensed clinicians offer therapy, psychiatry, and crisis intervention services.",
        "A community mental health center in {city} dedicated to holistic wellness. We offer individual and group therapy, substance abuse treatment, and wellness programs.",
        "Serving {city} with evidence-based mental health treatment for all ages. Sliding scale fees ensure no one is turned away due to inability to pay.",
        "Committed to breaking the stigma of mental illness in {city}. We provide counseling, support groups, and educational programs for individuals and families.",
        "A trusted mental health resource in {city} offering comprehensive behavioral health services including crisis support, therapy, and psychiatric care.",
    ],
    "Legal Aid": [
        "Providing free civil legal services to low-income {city} residents. Our attorneys handle housing, family law, immigration, and consumer protection cases.",
        "A pro bono legal center in {city} ensuring equal access to justice. We offer legal representation, advice clinics, and community legal education.",
        "Serving {city}'s underserved communities with free legal assistance in immigration, tenant rights, family law, and public benefits matters.",
        "Dedicated to justice and equity in {city}. Our legal team provides representation, advocacy, and empowerment through legal education and outreach.",
        "A community law office in {city} fighting for the rights of those who cannot afford private attorneys. Free consultations and representation available.",
    ],
    "Employment": [
        "Empowering {city} residents with the skills, training, and connections needed to achieve meaningful employment and career advancement.",
        "A comprehensive workforce development center in {city} offering job training, placement services, and career counseling to job seekers of all backgrounds.",
        "Helping {city} job seekers build careers through vocational training, resume development, and employer partnerships that lead to real opportunities.",
        "Dedicated to reducing unemployment in {city} through innovative training programs, career coaching, and strong employer networks.",
        "A one-stop career center in {city} providing job seekers with the tools and resources needed to find and keep good jobs.",
    ],
    "Disaster Relief": [
        "Ready to respond when disaster strikes {city}. Our trained volunteers provide emergency relief, shelter, and long-term recovery support.",
        "A disaster preparedness and response organization serving {city}. We help communities prepare for, respond to, and recover from emergencies.",
        "Providing comprehensive disaster relief services to {city} residents including emergency supplies, temporary housing, and recovery case management.",
        "Building community resilience in {city} through disaster preparedness training, emergency response, and long-term recovery programs.",
        "Serving {city} during times of crisis with immediate relief services and long-term recovery support for individuals and families affected by disasters.",
    ],
    "Senior Support": [
        "Enriching the lives of older adults in {city} through social programs, health services, and assistance that promotes independent living.",
        "A comprehensive resource center for {city} seniors offering meals, transportation, social activities, and connections to vital community services.",
        "Supporting {city}'s aging population with dignity-focused services including home care, health screenings, and caregiver support programs.",
        "Dedicated to helping {city} seniors age in place with grace. We provide meals, companionship, transportation, and benefits counseling.",
        "A trusted partner for {city}'s older adults and their families, offering programs that enhance quality of life and promote healthy aging.",
    ],
    "Youth Programs": [
        "Inspiring and empowering the young people of {city} through education, mentoring, and enrichment programs that build bright futures.",
        "A vibrant youth center in {city} offering after-school programs, tutoring, sports, and leadership development for children and teens.",
        "Dedicated to helping {city}'s youth reach their full potential through academic support, career exploration, and positive youth development.",
        "Creating safe spaces for {city}'s young people to learn, grow, and thrive through comprehensive after-school and summer programs.",
        "Building tomorrow's leaders in {city} through mentoring, STEM education, arts programs, and community engagement opportunities for youth.",
    ],
    "Financial Assistance": [
        "Helping {city} families achieve financial stability through emergency assistance, financial coaching, and connections to public benefits.",
        "A financial empowerment center in {city} providing free tax preparation, benefits screening, and financial counseling to low-income residents.",
        "Committed to economic justice in {city}. We offer rent assistance, utility help, and comprehensive financial education programs.",
        "Providing a financial safety net for {city} residents in crisis. Services include emergency aid, budget counseling, and benefits enrollment.",
        "Empowering {city} families to build financial security through education, coaching, and access to resources that promote economic mobility.",
    ],
    "Blood Donation": [
        "Serving {city}'s hospitals and patients with a safe, reliable blood supply. Donate blood and save lives in your community.",
        "A community blood bank in {city} providing life-saving blood products to local hospitals. Regular donors are the backbone of our mission.",
        "Dedicated to maintaining {city}'s blood supply through community blood drives, donor recruitment, and public health education.",
        "Connecting generous {city} donors with patients in need. Every donation can save up to three lives in our community.",
        "A vital part of {city}'s healthcare infrastructure, ensuring blood products are available when patients need them most.",
    ],
}

WEBSITES = {
    "Food Bank": ["feedingfamilies", "communityharvest", "nourishcenter", "foodpantry", "mealshare"],
    "Shelter": ["hopeshelter", "safehavencenter", "newbeginnings", "housinginitiative", "compasshouse"],
    "Mental Health": ["behavioralhealth", "wellnesscenter", "mindbridge", "mentalhealthcommunity", "serenitywell"],
    "Legal Aid": ["legalaidcenter", "probonolegal", "justiceforall", "communitylaw", "equaljustice"],
    "Employment": ["workforcedev", "careerpathways", "joblinkusa", "employmentsolutions", "workforceone"],
    "Disaster Relief": ["disasterresponse", "emergencyrelief", "communityresilience", "crisisrecovery", "disasteraid"],
    "Senior Support": ["seniorresources", "agingservices", "goldenyearscenter", "eldercare", "seniorcompanions"],
    "Youth Programs": ["youthdev", "boysgirlsalliance", "youngleaders", "teenresource", "futurebuilders"],
    "Financial Assistance": ["financialpower", "communityaction", "economichope", "financialwellness", "prosperitypartners"],
    "Blood Donation": ["bloodservices", "communityblood", "lifestream", "donateblood", "vitalblood"],
}


def generate_phone():
    """Generate a realistic US phone number."""
    area = random.choice([212, 213, 312, 713, 602, 215, 210, 619, 214, 408,
                          718, 323, 773, 832, 480, 267, 726, 858, 469, 669])
    return f"({area}) {random.randint(200,999)}-{random.randint(1000,9999)}"


def generate_email(name):
    """Generate a contact email from organization name."""
    domain = name.lower().replace(" ", "").replace("'", "").replace("&", "and")
    domain = domain[:20]
    return f"info@{domain}.org"


def generate_resources():
    """Generate all 500 community resource organizations."""
    resources = []
    resource_id = 1

    for city_data in CITIES:
        city = city_data["city"]
        state = city_data["state"]
        base_lat = city_data["lat"]
        base_lon = city_data["lon"]
        streets = city_data["streets"]
        zip_prefix = city_data["zip_prefix"]

        for cat_name, cat_data in CATEGORIES.items():
            for i in range(5):
                name = cat_data["name_templates"][i].format(city=city)
                street_num = random.randint(100, 9999)
                street = streets[i % len(streets)]
                zip_suffix = str(random.randint(10, 99))
                address = f"{street_num} {street}, {city}, {state} {zip_prefix}{zip_suffix}"

                lat = base_lat + random.uniform(-0.05, 0.05)
                lon = base_lon + random.uniform(-0.05, 0.05)

                website_base = WEBSITES[cat_name][i]
                city_slug = city.lower().replace(" ", "")

                is_emergency = cat_name in ["Shelter", "Disaster Relief", "Mental Health"] and i < 2

                resource = {
                    "id": resource_id,
                    "name": name,
                    "category": cat_name,
                    "city": city,
                    "state": state,
                    "address": address,
                    "phone": generate_phone(),
                    "email": generate_email(name),
                    "website": f"https://www.{website_base}{city_slug}.org",
                    "description": DESCRIPTIONS[cat_name][i].format(city=city),
                    "services": cat_data["services"][i],
                    "eligibility": cat_data["eligibility"][i],
                    "opening_hours": random.choice(OPENING_HOURS),
                    "languages": random.choice(LANGUAGES),
                    "accessibility": random.choice(ACCESSIBILITY),
                    "emergency": is_emergency,
                    "latitude": round(lat, 6),
                    "longitude": round(lon, 6),
                    "tags": cat_data["tags"],
                }
                resources.append(resource)
                resource_id += 1

    return resources


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, "data")
    os.makedirs(data_dir, exist_ok=True)

    output_path = os.path.join(data_dir, "resources.json")
    resources = generate_resources()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(resources, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(resources)} organizations")
    print(f"Saved to: {output_path}")

    # Print statistics
    categories = {}
    cities = {}
    for r in resources:
        categories[r["category"]] = categories.get(r["category"], 0) + 1
        cities[r["city"]] = cities.get(r["city"], 0) + 1

    print(f"\nCategories ({len(categories)}):")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")

    print(f"\nCities ({len(cities)}):")
    for city, count in sorted(cities.items()):
        print(f"  {city}: {count}")
