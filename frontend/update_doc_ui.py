import os
import re

file_path = "src/pages/DoctorRecommendation.jsx"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = """                          <h4 className="font-bold text-slate-900">{doc.full_name}</h4>
                          <p className="text-sm text-slate-600">{doc.specialization}</p>
                          <p className="text-xs text-slate-500 mt-1">{doc.bio}</p>"""

new_block = """                          <h4 className="font-bold text-slate-900">{doc.full_name}</h4>
                          <p className="text-sm text-slate-600 font-medium text-blue-700">{doc.specialization} &bull; {doc.experience_years} yrs exp &bull; ⭐ {doc.rating}</p>
                          <p className="text-xs text-slate-600 mt-1 font-medium">🏥 {doc.hospital_clinic}, {doc.city}</p>
                          <p className="text-xs text-slate-500 mt-1">Available: {doc.available_days?.join(", ")} | {doc.consultation_type}</p>
                          <p className="text-xs text-slate-500 mt-1 line-clamp-1">{doc.bio}</p>"""

content = content.replace(old_block, new_block)

old_other = """                          <h4 className="font-bold text-slate-900 text-sm">{doc.full_name}</h4>
                          <p className="text-xs text-slate-600">{doc.specialization}</p>"""

new_other = """                          <h4 className="font-bold text-slate-900 text-sm">{doc.full_name}</h4>
                          <p className="text-xs text-slate-600">{doc.specialization}</p>
                          <p className="text-[10px] text-slate-500">⭐ {doc.rating} | {doc.hospital_clinic}</p>"""

content = content.replace(old_other, new_other)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated DoctorRecommendation.jsx")
