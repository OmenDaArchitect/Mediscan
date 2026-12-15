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
        tagline="Educational engineering calculators and material comparison",
        description=(
            "Work through basic mechanics calculations (stress and strain, force and motion, work, "
            "energy, power, torque and thermal expansion) with every formula and step shown, convert "
            "engineering units, and compare sourced material property values side by side."
        ),
        input_types=["Numeric values with units", "Material selection"],
        can_do=[
            "Calculate normal stress, strain, Young's modulus and axial elongation",
            "Apply F = m·a, weight and constant-acceleration motion",
            "Calculate work, kinetic and potential energy, power and torque",
            "Calculate linear and volumetric thermal expansion",
            "Convert force, stress, energy, power, torque, temperature and other units",
            "Compare material values with the source, table, basis and temperature of each",
        ],
        cannot_do=[
            "Certify structural safety or provide engineering approval",
            "Decide whether a part or material is suitable for a use",
            "Replace design-grade material data from suppliers or standards",
        ],
        features=[
            ModuleFeature(name="Stress and strain", description="σ = F/A, ε = ΔL/L₀, Hooke's law, axial elongation; four cross-sections", status="implemented"),
            ModuleFeature(name="Force and motion", description="F = m·a, weight, constant-acceleration kinematics", status="implemented"),
            ModuleFeature(name="Work, energy, power and torque", description="W = F·d·cos θ, KE, PE, P = W/t, P = F·v, τ = F·r·sin θ, P = τ·ω", status="implemented"),
            ModuleFeature(name="Thermal expansion", description="ΔL = α·L₀·ΔT, ΔV ≈ 3α·V₀·ΔT, α from measurement", status="implemented"),
            ModuleFeature(name="Engineering unit converter", description="17 categories including SI and US customary units", status="implemented"),
            ModuleFeature(name="Material browser and comparison", description="Filter, compare 2–6 materials, bar chart, E/ρ and σy/ρ", status="implemented"),
            ModuleFeature(name="Verified material dataset", description="Values from public-domain sources such as MIL-HDBK-5J and NIST; awaiting verified data", status="planned"),
        ],
        planned_phase=5,
        disclaimer="Educational calculations and sourced reference values only; not a safety assessment, design approval or certification.",
    ),
    ModuleInfo(
        id="health",
        name="MEDISCAN HEALTH",
        tagline="Educational image-quality analysis",
        description=(
            "Upload a JPEG or PNG image to check its file properties and technical quality "
            "indicators such as brightness, contrast, clipping and sharpness. Images are processed "
            "in memory and never stored; only the results are kept in history."
        ),
        input_types=["JPEG or PNG image (≤ 10 MB, ≤ 40 megapixels)"],
        can_do=[
            "Validate the file type from its contents, its size and its dimensions",
            "Report format, dimensions, bit depth and colour storage",
            "Measure brightness, contrast, tonal range, clipping, sharpness and histogram entropy",
            "Explain each quality note with the rule of thumb behind it",
        ],
        cannot_do=[
            "Diagnose diseases or conditions, or detect findings in an image",
            "Recommend treatment or medication",
            "Interpret medical images or claim clinical-grade accuracy",
        ],
        features=[
            ModuleFeature(name="Secure image upload", description="JPEG/PNG checked by content; size and pixel limits; in memory only, never stored", status="implemented"),
            ModuleFeature(name="Image metadata", description="Format, dimensions, bit depth, colour storage; no file name or EXIF kept", status="implemented"),
            ModuleFeature(name="Quality indicators", description="Brightness, contrast, tonal range, clipping, sharpness (Laplacian variance), entropy, histogram", status="implemented"),
        ],
        planned_phase=6,
        disclaimer="Educational image processing only. MEDISCAN does not diagnose or give medical advice.",
    ),
]


def list_modules() -> list[ModuleInfo]:
    return list(_MODULES)
