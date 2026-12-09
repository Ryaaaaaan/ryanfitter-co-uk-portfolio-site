// Owner-supplied menu screenshot: names and price snapshot, not a live price list.
// All descriptions are labelled placeholders; the four shared photos are illustrative.
// No options, availability, allergens, delivery charges or ordering are represented.
const IMAGES = {
  'strips.jpg': './assets/images/strips.jpg',
  'burger.jpg': './assets/images/burger.jpg',
  'shawarma.jpg': './assets/images/shawarma.jpg',
  'pizza.jpg': './assets/images/pizza-feature.jpg',
};
const menuItems = [
  {
    "id": "item-001",
    "category": "Meal Deals",
    "name": "1) Fillet Burger Meal",
    "samplePrice": 649,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": true
  },
  {
    "id": "item-002",
    "category": "Meal Deals",
    "name": "2) Sizzler Burger Meal",
    "samplePrice": 649,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-003",
    "category": "Meal Deals",
    "name": "3) Supreme Fillet Burger Meal",
    "samplePrice": 749,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": true
  },
  {
    "id": "item-004",
    "category": "Meal Deals",
    "name": "4) Sizzler Supreme Burger Meal",
    "samplePrice": 749,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": true
  },
  {
    "id": "item-005",
    "category": "Meal Deals",
    "name": "5) Combo Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-006",
    "category": "Meal Deals",
    "name": "6) Value Box",
    "samplePrice": 749,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": true
  },
  {
    "id": "item-007",
    "category": "Meal Deals",
    "name": "7) Rolo Meal",
    "samplePrice": 689,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "shawarma.jpg",
    "popular": true
  },
  {
    "id": "item-008",
    "category": "Meal Deals",
    "name": "8) Mini Bucket",
    "samplePrice": 1489,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-009",
    "category": "Meal Deals",
    "name": "9) Party Bucket",
    "samplePrice": 1799,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-010",
    "category": "Meal Deals",
    "name": "10) Family Bucket",
    "samplePrice": 1699,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-011",
    "category": "Meal Deals",
    "name": "11) Veggie Burger Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-012",
    "category": "Meal Deals",
    "name": "12) Strip Burger Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-013",
    "category": "Meal Deals",
    "name": "13) Fish Burger Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-014",
    "category": "Meal Deals",
    "name": "14) Classic Burger Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-015",
    "category": "Meal Deals",
    "name": "15) Quarter Pounder Burger Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-016",
    "category": "Meal Deals",
    "name": "16) Half Pounder Burger Meal",
    "samplePrice": 749,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-017",
    "category": "Meal Deals",
    "name": "30) Boneless Meal",
    "samplePrice": 589,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-018",
    "category": "Meal Deals",
    "name": "31) Maxi Meal",
    "samplePrice": 789,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-019",
    "category": "Meal Deals",
    "name": "32) Mini Mix",
    "samplePrice": 1350,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-020",
    "category": "Meal Deals",
    "name": "33) Mega Combo",
    "samplePrice": 1299,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-021",
    "category": "Meal Deals",
    "name": "34) Family Offer",
    "samplePrice": 1799,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-022",
    "category": "Meal Deals",
    "name": "35) Boneless Bucket",
    "samplePrice": 1899,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-023",
    "category": "Meal Deals",
    "name": "36) Maxi Bucket",
    "samplePrice": 3299,
    "description": "A meal-deal favourite for your next takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-024",
    "category": "Special Offers",
    "name": "Any 2 × 10″ Pizzas",
    "samplePrice": 1399,
    "description": "A menu combination shown in the supplied reference.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-025",
    "category": "Special Offers",
    "name": "Any 2 × 12″ Pizzas",
    "samplePrice": 1699,
    "description": "A menu combination shown in the supplied reference.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-026",
    "category": "Special Offers",
    "name": "7″ Pizza Meal",
    "samplePrice": 589,
    "description": "A menu combination shown in the supplied reference.",
    "image": "pizza.jpg",
    "popular": true
  },
  {
    "id": "item-027",
    "category": "Special Offers",
    "name": "Wings Meal",
    "samplePrice": 589,
    "description": "A menu combination shown in the supplied reference.",
    "image": "strips.jpg",
    "popular": true
  },
  {
    "id": "item-028",
    "category": "Special Offers",
    "name": "10″ Pizza Meal Deal!",
    "samplePrice": 989,
    "description": "A menu combination shown in the supplied reference.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-029",
    "category": "Pizzas",
    "name": "Dixy’s Special Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-030",
    "category": "Pizzas",
    "name": "Margherita Pizza",
    "samplePrice": 549,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-031",
    "category": "Pizzas",
    "name": "Pepperoni Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-032",
    "category": "Pizzas",
    "name": "Spicy Chicken Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": true
  },
  {
    "id": "item-033",
    "category": "Pizzas",
    "name": "Chicken Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-034",
    "category": "Pizzas",
    "name": "Spicy Mince Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-035",
    "category": "Pizzas",
    "name": "Tonne Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-036",
    "category": "Pizzas",
    "name": "Vegetarian Pizza",
    "samplePrice": 689,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-037",
    "category": "Pizzas",
    "name": "Tropical Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-038",
    "category": "Pizzas",
    "name": "Prosciutto & Funghi Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-039",
    "category": "Pizzas",
    "name": "Pineapple Delight Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-040",
    "category": "Pizzas",
    "name": "Sicilian Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-041",
    "category": "Pizzas",
    "name": "Seafood Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-042",
    "category": "Pizzas",
    "name": "Spicy Beef Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-043",
    "category": "Pizzas",
    "name": "Hot Shot Pizza",
    "samplePrice": 789,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-044",
    "category": "Pizzas",
    "name": "Americana Pizza",
    "samplePrice": 789,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-045",
    "category": "Pizzas",
    "name": "Oriental Pizza",
    "samplePrice": 789,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-046",
    "category": "Pizzas",
    "name": "Chicken Special Pizza",
    "samplePrice": 729,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-047",
    "category": "Pizzas",
    "name": "Quattro Stagioni Pizza",
    "samplePrice": 789,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-048",
    "category": "Pizzas",
    "name": "Meat Feast Pizza",
    "samplePrice": 749,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-049",
    "category": "Pizzas",
    "name": "Asian Special",
    "samplePrice": 789,
    "description": "A pizza-night pick to explore in the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-050",
    "category": "Garlic Breads",
    "name": "Garlic Bread",
    "samplePrice": 449,
    "description": "A garlic-bread option from the supplied menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-051",
    "category": "Garlic Breads",
    "name": "Garlic Bread with Tomato",
    "samplePrice": 489,
    "description": "A garlic-bread option from the supplied menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-052",
    "category": "Garlic Breads",
    "name": "Garlic Supreme",
    "samplePrice": 649,
    "description": "A garlic-bread option from the supplied menu.",
    "image": "pizza.jpg",
    "popular": true
  },
  {
    "id": "item-053",
    "category": "Garlic Breads",
    "name": "Garlic Mushroom Supreme",
    "samplePrice": 749,
    "description": "A garlic-bread option from the supplied menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-054",
    "category": "Chicken",
    "name": "Chicken",
    "samplePrice": 200,
    "description": "A chicken favourite from the sample selection.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-055",
    "category": "Chicken",
    "name": "Dixy Wings",
    "samplePrice": 229,
    "description": "A chicken favourite from the sample selection.",
    "image": "strips.jpg",
    "popular": true
  },
  {
    "id": "item-056",
    "category": "Chicken",
    "name": "BBQ Wings",
    "samplePrice": 249,
    "description": "A chicken favourite from the sample selection.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-057",
    "category": "Chicken",
    "name": "Nuggets",
    "samplePrice": 189,
    "description": "A chicken favourite from the sample selection.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-058",
    "category": "Chicken",
    "name": "Popcorn Chicken",
    "samplePrice": 189,
    "description": "A chicken favourite from the sample selection.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-059",
    "category": "Boneless Chicken",
    "name": "Chicken Strip Burger - Regular",
    "samplePrice": 350,
    "description": "A boneless-chicken option to discover.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-060",
    "category": "Boneless Chicken",
    "name": "Chicken Strip Burger - Meal",
    "samplePrice": 549,
    "description": "A boneless-chicken option to discover.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-061",
    "category": "Boneless Chicken",
    "name": "Mega Burger - Regular",
    "samplePrice": 450,
    "description": "A boneless-chicken option to discover.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-062",
    "category": "Boneless Chicken",
    "name": "Mega Burger - Meal",
    "samplePrice": 689,
    "description": "A boneless-chicken option to discover.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-063",
    "category": "Boneless Chicken",
    "name": "Chicken Strips",
    "samplePrice": 90,
    "description": "A boneless-chicken option to discover.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-064",
    "category": "Boneless Chicken",
    "name": "Chicken Strips Meal",
    "samplePrice": 589,
    "description": "A boneless-chicken option to discover.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-065",
    "category": "Boneless Chicken",
    "name": "Popcorn Chicken Meal",
    "samplePrice": 589,
    "description": "A boneless-chicken option to discover.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-066",
    "category": "Special Burgers",
    "name": "Classic Burger",
    "samplePrice": 289,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-067",
    "category": "Special Burgers",
    "name": "Quarter Pounder Beef Burger",
    "samplePrice": 389,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-068",
    "category": "Special Burgers",
    "name": "Half Pounder Beef Burger",
    "samplePrice": 489,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-069",
    "category": "Special Burgers",
    "name": "Fillet Burger",
    "samplePrice": 350,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-070",
    "category": "Special Burgers",
    "name": "Spicy Sizzler Burger",
    "samplePrice": 389,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-071",
    "category": "Special Burgers",
    "name": "Supreme Fillet Burger",
    "samplePrice": 500,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-072",
    "category": "Special Burgers",
    "name": "Supreme Sizzler Fillet Burger",
    "samplePrice": 500,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-073",
    "category": "Special Burgers",
    "name": "Fish Burger",
    "samplePrice": 389,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-074",
    "category": "Special Burgers",
    "name": "Veggie Burger",
    "samplePrice": 389,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-075",
    "category": "Special Burgers",
    "name": "Maxi Burger",
    "samplePrice": 550,
    "description": "A burger pick from the supplied menu selection.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-076",
    "category": "Wraps",
    "name": "Rolo Wrap (regular)",
    "samplePrice": 489,
    "description": "A wrap option to explore in the sample menu.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-077",
    "category": "Wraps",
    "name": "Rolo Wrap (spicy)",
    "samplePrice": 489,
    "description": "A wrap option to explore in the sample menu.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-078",
    "category": "Wraps",
    "name": "Grilled Peri-Peri Wrap",
    "samplePrice": 589,
    "description": "A wrap option to explore in the sample menu.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-079",
    "category": "Wraps",
    "name": "Fiery Rolo Wrap",
    "samplePrice": 549,
    "description": "A wrap option to explore in the sample menu.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-080",
    "category": "Side Orders",
    "name": "Fries",
    "samplePrice": 170,
    "description": "A side option to accompany a takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-081",
    "category": "Side Orders",
    "name": "Onion Rings",
    "samplePrice": 139,
    "description": "A side option to accompany a takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-082",
    "category": "Side Orders",
    "name": "Coleslaw",
    "samplePrice": 150,
    "description": "A side option to accompany a takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-083",
    "category": "Side Orders",
    "name": "BBQ Beans",
    "samplePrice": 150,
    "description": "A side option to accompany a takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-084",
    "category": "Side Orders",
    "name": "Corn on the Cob",
    "samplePrice": 249,
    "description": "A side option to accompany a takeaway.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-085",
    "category": "Dips",
    "name": "Dip",
    "samplePrice": 40,
    "description": "A dip listed in the supplied menu reference.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-086",
    "category": "Desserts",
    "name": "Chocolate Fudge Cake",
    "samplePrice": 295,
    "description": "A dessert option to round off the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-087",
    "category": "Desserts",
    "name": "Strawberry Cheesecake",
    "samplePrice": 295,
    "description": "A dessert option to round off the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-088",
    "category": "Desserts",
    "name": "Doughnut",
    "samplePrice": 120,
    "description": "A dessert option to round off the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-089",
    "category": "Desserts",
    "name": "Apple Pie",
    "samplePrice": 220,
    "description": "A dessert option to round off the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-090",
    "category": "Desserts",
    "name": "Kulfi Ice Original",
    "samplePrice": 299,
    "description": "A dessert option to round off the sample menu.",
    "image": "pizza.jpg",
    "popular": false
  },
  {
    "id": "item-091",
    "category": "Kids Meal",
    "name": "Kids Chicken Corn",
    "samplePrice": 529,
    "description": "A kids’ menu selection from the reference.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-092",
    "category": "Kids Meal",
    "name": "Kids Apple Pie",
    "samplePrice": 529,
    "description": "A kids’ menu selection from the reference.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-093",
    "category": "Kids Meal",
    "name": "Kids Classic Burger",
    "samplePrice": 499,
    "description": "A kids’ menu selection from the reference.",
    "image": "burger.jpg",
    "popular": false
  },
  {
    "id": "item-094",
    "category": "Kids Meal",
    "name": "Kids 1 Piece of Chicken",
    "samplePrice": 489,
    "description": "A kids’ menu selection from the reference.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-095",
    "category": "Kids Meal",
    "name": "Kids 4 Chicken Nuggets",
    "samplePrice": 489,
    "description": "A kids’ menu selection from the reference.",
    "image": "strips.jpg",
    "popular": false
  },
  {
    "id": "item-096",
    "category": "Drinks",
    "name": "Tango Orange - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-097",
    "category": "Drinks",
    "name": "Pepsi",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-098",
    "category": "Drinks",
    "name": "Sprite - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-099",
    "category": "Drinks",
    "name": "Diet Pepsi - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-100",
    "category": "Drinks",
    "name": "Pepsi Max - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-101",
    "category": "Drinks",
    "name": "Irn Bru - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-102",
    "category": "Drinks",
    "name": "Water Bottle - 500ml",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-103",
    "category": "Drinks",
    "name": "Rubicon Mango - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-104",
    "category": "Drinks",
    "name": "Rubicon Passion - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-105",
    "category": "Drinks",
    "name": "Tango Apple - 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  },
  {
    "id": "item-106",
    "category": "Drinks",
    "name": "Vimto 0.33L",
    "samplePrice": 150,
    "description": "A drink option listed in the supplied reference.",
    "image": "shawarma.jpg",
    "popular": false
  }
];
const menuCategories = ["Meal Deals", "Special Offers", "Pizzas", "Garlic Breads", "Chicken", "Boneless Chicken", "Special Burgers", "Wraps", "Side Orders", "Dips", "Desserts", "Kids Meal", "Drinks"];
const featuredIds = ["item-032", "item-001", "item-064", "item-076"];
const meals = featuredIds.map(id => menuItems.find(item => item.id === id));
