from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD


BASE_NS = Namespace("http://example.org/enterprise-ontology#")


XSD_MAP = {
    "string": XSD.string,
    "int": XSD.integer,
    "integer": XSD.integer,
    "float": XSD.float,
    "double": XSD.double,
    "bool": XSD.boolean,
    "boolean": XSD.boolean,
    "date": XSD.date,
    "datetime": XSD.dateTime,
}


def build_graph(ontology_model: Dict[str, Any], instances: Dict[str, Any]) -> Graph:
    g = Graph()
    g.bind("ex", BASE_NS)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)

    for cls in ontology_model.get("classes", []):
        cls_uri = BASE_NS[cls["name"]]
        g.add((cls_uri, RDF.type, OWL.Class))
        if desc := cls.get("description"):
            g.add((cls_uri, RDFS.comment, Literal(desc)))
        if parent := cls.get("parent"):
            g.add((cls_uri, RDFS.subClassOf, BASE_NS[parent]))

    for prop in ontology_model.get("object_properties", []):
        prop_uri = BASE_NS[prop["name"]]
        g.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g.add((prop_uri, RDFS.domain, BASE_NS[prop["domain"]]))
        g.add((prop_uri, RDFS.range, BASE_NS[prop["range"]]))

    for prop in ontology_model.get("data_properties", []):
        prop_uri = BASE_NS[prop["name"]]
        g.add((prop_uri, RDF.type, OWL.DatatypeProperty))
        g.add((prop_uri, RDFS.domain, BASE_NS[prop["domain"]]))
        dtype = XSD_MAP.get(str(prop.get("range", "string")).lower(), XSD.string)
        g.add((prop_uri, RDFS.range, dtype))

    for class_name, rows in instances.items():
        class_uri = BASE_NS[class_name]
        for idx, row in enumerate(rows):
            entity_uri = BASE_NS[f"{class_name}_{idx+1}"]
            g.add((entity_uri, RDF.type, class_uri))
            for key, val in row.items():
                predicate = BASE_NS[str(key)]
                if val is not None and val != "":
                    g.add((entity_uri, predicate, Literal(str(val))))

    return g


def serialize_graph(g: Graph, output_dir: str) -> Dict[str, str]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    ttl_path = out / "ontology.ttl"
    rdf_path = out / "ontology.rdf"
    owl_path = out / "ontology.owl"

    g.serialize(destination=str(ttl_path), format="turtle")
    g.serialize(destination=str(rdf_path), format="xml")
    g.serialize(destination=str(owl_path), format="pretty-xml")

    return {"ttl": str(ttl_path), "rdf": str(rdf_path), "owl": str(owl_path)}
