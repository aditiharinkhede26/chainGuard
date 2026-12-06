import sqlite3
import networkx as nx


# ==========================================
# PRODUCT RELATIONSHIP GRAPH
# ==========================================

def analyze_product_network():

    connection = sqlite3.connect("chainguard.db")

    cursor = connection.cursor()

    cursor.execute("""
    SELECT
        Manufacturers.manufacturer_id,
        Manufacturers.company_name,
        Products.product_id,
        Products.product_name,
        COUNT(Scan_History.scan_id)
    FROM Manufacturers
    JOIN Products
    ON Manufacturers.manufacturer_id = Products.manufacturer_id
    LEFT JOIN Scan_History
    ON Products.product_id = Scan_History.product_id
    GROUP BY Products.product_id
    """)

    records = cursor.fetchall()

    connection.close()

    # Create directed graph
    graph = nx.DiGraph()

    for record in records:

        manufacturer_id, company, product_id, product_name, scan_count = record

        manufacturer_node = f"Manufacturer_{manufacturer_id}"
        product_node = f"Product_{product_id}"

        # Add manufacturer
        graph.add_node(
            manufacturer_node,
            name=company,
            type="Manufacturer"
        )

        # Add product
        graph.add_node(
            product_node,
            name=product_name,
            type="Product",
            scan_count=scan_count
        )

        # Connect manufacturer to product
        graph.add_edge(
            manufacturer_node,
            product_node,
            relationship="Manufactures"
        )

    # Calculate graph information
    return {
        "Total Manufacturers": sum(
            1 for n, d in graph.nodes(data=True)
            if d["type"] == "Manufacturer"
        ),

        "Total Products": sum(
            1 for n, d in graph.nodes(data=True)
            if d["type"] == "Product"
        ),

        "Total Relationships": graph.number_of_edges(),

        "Product Scan Activity": [
            {
                "Product": data["name"],
                "Total Scans": data["scan_count"]
            }
            for _, data in graph.nodes(data=True)
            if data["type"] == "Product"
        ]
    }