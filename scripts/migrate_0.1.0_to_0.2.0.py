"""One-off migration: paper version FPO 0.1.0 -> corrected FPO 0.2.0.
Usage: python3 migrate.py <in.ttl> <out.ttl>
"""
import sys
from rdflib import Graph, Namespace, URIRef, Literal, BNode, RDF, RDFS, OWL, XSD
from rdflib.namespace import DCTERMS

FPO = Namespace("https://w3id.org/fpo#")
VANN = Namespace("http://purl.org/vocab/vann/")
BADVANN = Namespace("https://vocab.org/vann/")
ONT = URIRef("https://w3id.org/fpo")
VS = Namespace("http://www.w3.org/2003/06/sw-vocab-status/ns#")

src, out = sys.argv[1], sys.argv[2]
g = Graph()
g.parse(src)

def en(s):
    return Literal(s, lang="en")

# ---------------------------------------------------------------- renames
RENAMES = {
    "Heigth": "Height",
    "DesignVolumen": "DesignVolume",
    "hasDesignVolumen": "hasDesignVolume",
}
for old, new in RENAMES.items():
    o, n = FPO[old], FPO[new]
    for p, ob in list(g.predicate_objects(o)):
        g.remove((o, p, ob)); g.add((n, p, ob))
    for s, p in list(g.subject_predicates(o)):
        g.remove((s, p, o)); g.add((s, p, n))

# ---------------------------------------------------------------- new terms
FUNC = [OWL.FunctionalProperty, OWL.AsymmetricProperty, OWL.IrreflexiveProperty]
NEW_CLASSES = ["InnerDiameter", "WallThickness", "AirTerminalType"]
for c in NEW_CLASSES:
    g.add((FPO[c], RDF.type, OWL.Class))
    g.add((FPO[c], RDFS.subClassOf, FPO.Property))
for p, rng in [("hasWallThickness", "WallThickness"), ("hasAirTerminalType", "AirTerminalType")]:
    g.add((FPO[p], RDF.type, OWL.ObjectProperty))
    g.add((FPO[p], RDFS.subPropertyOf, FPO.hasProperty))
    g.add((FPO[p], RDFS.range, FPO[rng]))
    for t in FUNC:
        g.add((FPO[p], RDF.type, t))
g.add((FPO.hasInnerDiameter, RDFS.range, FPO.InnerDiameter))

# make the characteristics consistent for single-valued sub-properties that lacked them
for p in ["hasInnerDiameter", "hasVolume", "hasFlowType", "hasCountedEfficiency"]:
    for t in FUNC:
        g.add((FPO[p], RDF.type, t))

# inner diameter shares the round/rectangular disjointness of outer diameter
g.add((FPO.hasInnerDiameter, OWL.propertyDisjointWith, FPO.hasWidth))
g.add((FPO.hasInnerDiameter, OWL.propertyDisjointWith, FPO.hasHeight))

# data properties
# hasValue: the union (double | string | time) is not OWL 2 DL (xsd:time) and makes
# xsd:decimal / xsd:integer values inconsistent. Any literal is allowed instead.
for rng in list(g.objects(FPO.hasValue, RDFS.range)):
    g.remove((FPO.hasValue, RDFS.range, rng))
    if isinstance(rng, BNode):
        g.remove((rng, None, None))
for s, p, o in list(g.triples((None, RDF.first, None))) + list(g.triples((None, RDF.rest, None))):
    g.remove((s, p, o))
g.add((FPO.hasValue, RDFS.range, RDFS.Literal))
g.remove((XSD.time, None, None))
g.add((FPO.hasDesignCondition, RDFS.domain, FPO.Property))
g.add((FPO.hasDesignCondition, RDFS.range, XSD.string))
g.add((FPO.hasCurve, RDFS.domain, FPO.Property))
g.add((FPO.hasCurve, RDF.type, OWL.FunctionalProperty))
g.add((FPO.Property, RDF.type, OWL.Class))
g.remove((FPO.Property, RDFS.subClassOf, OWL.Thing))  # redundant

# ---------------------------------------------------------------- labels & definitions
LABELS = {
    # classes
    "Height": "Height",
    "DesignVolume": "Design volume",
    "CountedEfficiency": "Counted efficiency",
    "FlowType": "Flow type",
    "FlowRateCurve": "Flow rate curve",
    "InsulationThermalConductivity": "Insulation thermal conductivity",
    "InnerDiameter": "Inner diameter",
    "WallThickness": "Wall thickness",
    "AirTerminalType": "Air terminal type",
    "DesignAirFlowRate": "Design airflow rate",
    # properties
    "hasDesignVolume": "design volume",
    "hasCountedEfficiency": "counted efficiency",
    "hasEfficiencyCurve": "efficiency curve",
    "hasFlowRateCurve": "flow rate curve",
    "hasFlowType": "flow type",
    "hasVolume": "volume",
    "hasCOP": "COP",
    "hasKv": "Kv",
    "hasKvs": "Kvs",
    "hasKvCondenser": "Kv condenser",
    "hasKvEvaporator": "Kv evaporator",
    "hasKvPrimary": "Kv primary",
    "hasKvSecondary": "Kv secondary",
    "hasDesignCondition": "design condition",
    "hasWallThickness": "wall thickness",
    "hasAirTerminalType": "air terminal type",
}
COMMENTS = {
    # ---- classes
    "Property": "A capacity- or size-related property of an HVAC component, interface or flow. A property carries its value and unit through fpo:hasValue and fpo:hasUnit.",
    "Angle": "The angle by which an elbow changes the direction of flow, measured between the centre lines of its two connections.",
    "COP": "Coefficient of performance: the ratio of the heat delivered by a heat pump to the electrical energy it consumes.",
    "CountedEfficiency": "The efficiency of a filter, based on the particle count concentration before and after the filter for particles of a given size distribution.",
    "CrossSectionalArea": "The area of the section of a component or interface perpendicular to the direction of flow.",
    "DamperPosition": "The position of a damper's blades, expressed as a blade angle or degree of opening.",
    "Density": "The mass of a fluid per unit volume.",
    "DesignAirFlowRate": "The minimum airflow rate an HVAC component must deliver at design conditions.",
    "DesignCoolingPower": "The minimum cooling power an HVAC component must deliver at design conditions.",
    "DesignHeatingPower": "The minimum heating power an HVAC component must deliver at design conditions.",
    "DesignRoomTemperature": "The room temperature an HVAC component is sized for, e.g. the maximum room temperature in summer or the minimum in winter (see fpo:hasDesignCondition).",
    "DesignVolume": "The minimum water storage capacity a storage device must provide.",
    "FlowDirection": "The direction in which a fluid flows, e.g. into or out of a port.",
    "FlowRate": "The volume of fluid that passes per unit time.",
    "FlowType": "The type of a flow, e.g. the medium carried or the role of the flow in the system.",
    "FractionOfMotorHeatToAirStream": "The fraction of a fan motor's heat that is released into the air stream.",
    "Head": "The pressure increase a pump gives the fluid, often expressed as the height of an equivalent fluid column.",
    "HeatCapacity": "The amount of heat required to raise the temperature of a material or fluid by one unit of temperature.",
    "HeatLoss": "The heat transferred from the inside of an HVAC component to its surroundings.",
    "Height": "The distance between the top and the bottom of an HVAC component or interface.",
    "InducedAirFlowRate": "The flow rate of room air that a chilled beam induces and recirculates with its primary air.",
    "InnerDiameter": "The diameter across the inside edges of a circular HVAC component or interface.",
    "InsulationThermalConductivity": "The rate at which heat is conducted through a unit area of insulation material.",
    "InsulationThickness": "The thickness of the insulation layer of a component.",
    "Kv": "The flow coefficient of a valve: the water flow rate in m³/h through the valve at a given valve position and a pressure drop of 1 bar.",
    "Kvs": "The flow coefficient of a fully open valve: the water flow rate in m³/h at a pressure drop of 1 bar.",
    "KvCondenser": "The flow coefficient of the condenser side of a heat pump: the water flow rate in m³/h at a pressure drop of 1 bar.",
    "KvEvaporator": "The flow coefficient of the evaporator side of a heat pump: the water flow rate in m³/h at a pressure drop of 1 bar.",
    "KvPrimary": "The flow coefficient of the primary side of a heat exchanger: the water flow rate in m³/h at a pressure drop of 1 bar.",
    "KvSecondary": "The flow coefficient of the secondary side of a heat exchanger: the water flow rate in m³/h at a pressure drop of 1 bar.",
    "Length": "The distance from end to end of an HVAC component or interface.",
    "MaterialClass": "A classification name that specifies the class of material a component is made of.",
    "MaterialType": "The material or materials an HVAC component is made of.",
    "OuterDiameter": "The diameter across the outside edges of a circular HVAC component or interface.",
    "PressureCurve": "A line graph describing the relationship between flow rate on the x-axis and pressure on the y-axis.",
    "PressureDrop": "The loss of pressure of a fluid flowing through an HVAC component or interface.",
    "Roughness": "The size of the irregularities of the inner surface of an HVAC component, used to calculate friction losses.",
    "Temperature": "The temperature of a fluid.",
    "ThermalConductivity": "The rate at which heat is conducted through a unit area of a material.",
    "UAValue": "The overall heat transfer coefficient of a heat exchanger multiplied by its heat transfer area.",
    "ValvePosition": "The position of a valve, expressed as a degree of opening.",
    "Velocity": "The speed at which a fluid moves through an HVAC component or interface.",
    "Volume": "The three-dimensional space occupied by a storage device or its content.",
    "WallThickness": "The thickness of the wall of a pipe, duct or fitting.",
    "AirTerminalType": "The type of an air terminal, e.g. inlet (supply) or outlet (exhaust).",
    "Zeta": "The local loss coefficient (ζ) of a fitting: its pressure drop relative to the dynamic pressure of the flow.",
    # ---- object properties
    "hasCOP": "Relates a heat pump to the property COP.",
    "hasCountedEfficiency": "Relates a filter to the property Counted efficiency.",
    "hasDesignRoomTemperature": "Relates a space, an air terminal, a chilled beam, or a space heater to the property Design room temperature.",
    "hasDesignVolume": "Relates a storage device to the property Design volume.",
    "hasFlowDirection": "Relates a component, port, or flow to the property Flow direction.",
    "hasFlowType": "Relates a component, port, or flow to the property Flow type.",
    "hasInsulationThermalConductivity": "Relates a heat exchanger, a storage device, a damper, a pipe, a duct, an elbow, a tee, a reduction, or a cap to the property Insulation thermal conductivity.",
    "hasInsulationThickness": "Relates a heat exchanger, a storage device, a damper, a pipe, a duct, an elbow, a tee, a reduction, or a cap to the property Insulation thickness.",
    "hasKvCondenser": "Relates a heat pump to the property Kv condenser.",
    "hasKvEvaporator": "Relates a heat pump to the property Kv evaporator.",
    "hasKvSecondary": "Relates a heat exchanger to the property Kv secondary.",
    "hasPressureDrop": "Relates a component, port, or flow to the property Pressure drop.",
    "hasValvePosition": "Relates a valve to the property Valve position.",
    "hasVolume": "Relates a storage device to the property Volume.",
    "hasWallThickness": "Relates a pipe, a duct, or a fitting to the property Wall thickness.",
    "hasAirTerminalType": "Relates an air terminal to the property Air terminal type.",
    "hasProperty": "Relates a component, an interface, or a flow to a capacity- or size-related property.",
    # ---- data properties
    "hasCurve": "A curve given as an array of points, serialized as a string.",
    "hasDesignCondition": "The condition a property is designed for, e.g. summer or winter.",
    "hasValue": "The value of a property: a number, a text, or a time, depending on the property.",
}
for k, v in LABELS.items():
    g.remove((FPO[k], RDFS.label, None)); g.add((FPO[k], RDFS.label, en(v)))
for k, v in COMMENTS.items():
    g.remove((FPO[k], RDFS.comment, None)); g.add((FPO[k], RDFS.comment, en(v)))

# hasDesignVolume had its label stored as a comment
# (handled: comment replaced above, label set above)

# ---------------------------------------------------------------- ontology metadata
for p in list(g.predicates(ONT, None)):
    if p != RDF.type:
        g.remove((ONT, p, None))
for p in [BADVANN.preferredNamespacePrefix, BADVANN.preferredNamespaceUri]:
    g.remove((p, None, None))
for p in [URIRef("http://purl.org/dc/terms/licence")]:
    g.remove((p, None, None))

meta = [
    (OWL.versionIRI, URIRef("https://w3id.org/fpo/0.2.0")),
    (OWL.versionInfo, Literal("0.2.0")),
    (OWL.priorVersion, URIRef("https://w3id.org/fpo/0.1.0")),
    (DCTERMS.title, en("Flow Properties Ontology")),
    (DCTERMS.description, en(
        "The Flow Properties Ontology (FPO) represents capacity- and size-related properties of "
        "HVAC components, their interfaces and the flows between them, for use in the building "
        "design phase. FPO extends the Flow Systems Ontology (FSO): FSO describes which components "
        "a system has and how they are connected, FPO describes how large they are and what they "
        "can deliver. Every property is a node of its own (an fpo:Property) that carries a value "
        "and a unit, so that properties can be annotated, versioned and checked individually.")),
    (DCTERMS.creator, Literal("Ali Kücükavci")),
    (DCTERMS.creator, Literal("Mads Holten Rasmussen")),
    (DCTERMS.creator, Literal("Christian Anker Hviid")),
    (DCTERMS.contributor, Literal("Mikki Seidenschnur")),
    (DCTERMS.contributor, Literal("Pieter Pauwels")),
    (DCTERMS.issued, Literal("2021-06-01", datatype=XSD.date)),
    (DCTERMS.modified, Literal("2026-11-22", datatype=XSD.date)),
    (DCTERMS.license, URIRef("https://creativecommons.org/licenses/by/4.0/")),
    (DCTERMS.bibliographicCitation, Literal(
        "Kücükavci, A., Seidenschnur, M., Pauwels, P., Rasmussen, M. H., & Hviid, C. A. (2024). "
        "Efficient management and compliance check of HVAC information in the building design "
        "phase using semantic web technologies. Semantic Web, 15(5), 1959-1989. "
        "https://doi.org/10.3233/SW-243595")),
    (RDFS.seeAlso, URIRef("https://doi.org/10.3233/SW-243595")),
    (RDFS.seeAlso, URIRef("https://w3id.org/fso")),
    (VANN.preferredNamespacePrefix, Literal("fpo")),
    (VANN.preferredNamespaceUri, Literal("https://w3id.org/fpo#")),
]
for p, o in meta:
    g.add((ONT, p, o))
for p in [DCTERMS.creator, DCTERMS.contributor, DCTERMS.description, DCTERMS.issued,
          DCTERMS.modified, DCTERMS.license, DCTERMS.title, DCTERMS.bibliographicCitation,
          VANN.preferredNamespacePrefix, VANN.preferredNamespaceUri]:
    g.add((p, RDF.type, OWL.AnnotationProperty))
g.remove((VS.term_status, None, None))  # declared but never used

# every term points back to the ontology
for s in set(g.subjects(RDF.type, None)):
    if str(s).startswith(str(FPO)):
        g.add((s, RDFS.isDefinedBy, ONT))

g.bind("fpo", FPO); g.bind("dcterms", DCTERMS); g.bind("vann", VANN)
g.bind("owl", OWL); g.bind("xsd", XSD)
# write the ontology header first, then the terms
head = Graph(namespace_manager=g.namespace_manager)
for t in g.triples((ONT, None, None)):
    head.add(t)
body = Graph(namespace_manager=g.namespace_manager)
for t in g:
    if t[0] != ONT:
        body.add(t)
h = head.serialize(format="turtle")
b = body.serialize(format="turtle")
prefixes = "".join(l + "\n" for l in b.splitlines() if l.startswith("@prefix"))
prefixes += "".join(l + "\n" for l in h.splitlines() if l.startswith("@prefix") and l + "\n" not in prefixes)
strip = lambda txt: "\n".join(l for l in txt.splitlines() if not l.startswith("@prefix")).strip()
open(out, "w", encoding="utf-8").write(prefixes + "\n" + strip(h) + "\n\n" + strip(b) + "\n")
print(len(g), "triples")
