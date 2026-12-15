"""The catalogue of MEDISCAN modules: what each does, cannot do, and its feature status.

This is the single source of truth for module descriptions. The frontend fetches it
from `/api/system/modules`, so the status labels shown to users always match the
backend. Update a feature's `status` only after it is implemented AND tested.
"""

from app.schemas.common import ModuleFeature, ModuleInfo

_MODULES: list[ModuleInfo] = [
    ModuleInfo(
        id="chemistry",
        name="MEDISCAN CHEM",
        tagline="Molecular descriptors from SMILES",
        description=(
            "Parse a SMILES string with RDKit, draw the 2D structure and calculate core "
            "molecular descriptors with a Lipinski Rule of Five summary."
        ),
        input_types=["SMILES text"],
        can_do=[
            "Validate SMILES and explain parse errors",
            "Calculate formula, molecular weight, LogP, H-bond donors and acceptors",
            "Summarise Lipinski Rule of Five compliance",
        ],
        cannot_do=[
            "Prove therapeutic effectiveness or safety",
            "Replace experimental measurement or specialist tools such as PubChem or SwissADME",
        ],
        features=[
            ModuleFeature(name="SMILES validation", description="Parse and reject invalid input with a clear message", status="implemented"),
            ModuleFeature(name="2D structure depiction", description="RDKit-generated SVG drawing", status="implemented"),
            ModuleFeature(name="Core descriptors", description="Formula, MW (g/mol), Crippen LogP, HBD, HBA", status="implemented"),
            ModuleFeature(name="Lipinski Rule of Five", description="Per-rule pass/fail and violation count", status="implemented"),
            ModuleFeature(name="Extended descriptors", description="TPSA (Å²), rotatable bonds, ring count", status="implemented"),
            ModuleFeature(name="Report export", description="JSON download and print-friendly report", status="implemented"),
        ],
        planned_phase=3,
        disclaimer="Descriptors are computational estimates and do not prove efficacy, safety or drug suitability.",
    ),
    ModuleInfo(
        id="laboratory",
        name="MEDISCAN LAB",
        tagline="Step-by-step laboratory calculations",
        description=(
            "Six defined laboratory calculators with unit handling, the formula used and "
            "every calculation step shown."
        ),
        input_types=["Numeric values with units"],
        can_do=[
            "Solution preparation, dilution (C₁V₁ = C₂V₂) and concentration conversion",
            "Beer–Lambert law and replicate statistics",
            "Unit conversion for mass, volume, amount, length, concentration, temperature and pressure",
        ],
        cannot_do=[
            "Replace calibrated instruments or validated laboratory procedures",
            "Provide certified measurements or professional interpretation",
        ],
        features=[
            ModuleFeature(name="Solution preparation", description="mass = molarity × volume × molar mass", status="implemented"),
            ModuleFeature(name="Dilution", description="C₁V₁ = C₂V₂, solve for any unknown", status="implemented"),
            ModuleFeature(name="Concentration conversion", description="Molarity ↔ molality ↔ g/L ↔ % w/v ↔ % w/w", status="implemented"),
            ModuleFeature(name="Beer–Lambert law", description="A = ε·l·c, solve for any unknown", status="implemented"),
            ModuleFeature(name="Replicate statistics", description="Mean, sample SD, %RSD and optional % error", status="implemented"),
            ModuleFeature(name="Unit converter", description="Mass, volume, amount, length, concentration, temperature, pressure", status="implemented"),
        ],
        planned_phase=4,
        disclaimer="Calculations are educational and do not replace validated laboratory procedures.",
    ),
    ModuleInfo(
        id="engineering",
        name="MEDISCAN ENGINEER",
        tagline="Material property comparison",
        description=(
            "Compare a small curated dataset of typical material properties side by side, "
            "with filters, charts, units and a source for every value."
        ),
        input_types=["Material selection", "Property filters"],
        can_do=[
            "Filter materials by category and property ranges",
            "Compare density, stiffness, strength, conductivity and melting point",
            "Show the source and units of every value",
        ],
        cannot_do=[
            "Certify structural safety or provide engineering approval",
            "Replace design-grade material data from suppliers or standards",
        ],
        features=[
            ModuleFeature(name="Curated dataset", description="~15–20 materials, textbook typical values with sources", status="planned"),
            ModuleFeature(name="Filters", description="Category and numeric range filters", status="planned"),
            ModuleFeature(name="Side-by-side comparison", description="Table of selected properties with units", status="planned"),
            ModuleFeature(name="Charts", description="Interactive bar charts and specific stiffness (E/ρ)", status="planned"),
        ],
        planned_phase=5,
        disclaimer="Typical reference values only; not design approval or safety certification.",
    ),
    ModuleInfo(
        id="health",
        name="MEDISCAN HEALTH",
        tagline="Educational image-quality analysis",
        description=(
            "Upload a JPEG or PNG image to check its format, dimensions and basic quality "
            "indicators such as brightness, contrast and blur. Images are processed in memory "
            "and never stored."
        ),
        input_types=["JPEG or PNG image (≤ 10 MB)"],
        can_do=[
            "Validate image type, size and contents",
            "Report dimensions, format and colour mode",
            "Estimate brightness, contrast, exposure and blur",
        ],
        cannot_do=[
            "Diagnose diseases or conditions",
            "Recommend treatment or medication",
            "Claim clinical accuracy",
        ],
        features=[
            ModuleFeature(name="Secure image upload", description="Type, size and content validation; in-memory only", status="planned"),
            ModuleFeature(name="Image metadata", description="Format, dimensions, colour mode", status="planned"),
            ModuleFeature(name="Quality indicators", description="Brightness, contrast, exposure, blur (Laplacian variance)", status="planned"),
        ],
        planned_phase=6,
        disclaimer="Educational image processing only. MEDISCAN does not diagnose or give medical advice.",
    ),
]


def list_modules() -> list[ModuleInfo]:
    return list(_MODULES)
