"""Markdown and JSON exporters for ProtocolOutput."""

from __future__ import annotations

import json


def to_json(protocol_output):
    return json.dumps(protocol_output.to_dict(), indent=2, ensure_ascii=False)


def to_markdown(protocol_output):
    lines = []
    use_case_name = {
        "analyze_week": "Analyze your week",
        "pre_shift": "Pre-shift schedule flip",
        "pre_trip": "Pre-trip jet-lag plan",
        "pre_dst": "Pre-DST gradual shift",
    }.get(protocol_output.use_case, protocol_output.use_case)
    lines.append(f"# Personal Circadian Phase Protocol")
    lines.append("")
    lines.append(f"**Use case:** {use_case_name}")
    lines.append("")
    pe = protocol_output.phase_estimate
    lines.append("## Current Phase Estimate")
    lines.append(f"- DLMO: ~{_h_str(pe.dlmo_hours_since_midnight)} (confidence: {pe.confidence}, SE +/-{pe.standard_error_hours} h)")
    lines.append("")
    lines.append("## Misalignment")
    lines.append(f"- Direction: {protocol_output.misalignment_direction}")
    lines.append(f"- Magnitude: {protocol_output.misalignment_magnitude_hours} h")
    lines.append("")
    lines.append("## Multi-Day Light Protocol")
    lines.append("")
    lines.append("| Date | Bright Light | Avoid Light | Rationale | Confidence |")
    lines.append("|---|---|---|---|---|")
    for day in protocol_output.days:
        bright = "; ".join(f"{a}-{b}" for (a, b) in day.bright_blocks)
        avoid = "; ".join(f"{a}-{b}" for (a, b) in day.avoid_blocks)
        rationale = day.rationale.replace("|", "\\|")
        lines.append(f"| {day.date} | {bright} | {avoid} | {rationale} | {day.confidence} |")
    lines.append("")
    if protocol_output.warnings:
        lines.append("## Warnings")
        for w in protocol_output.warnings:
            lines.append(f"- {w}")
        lines.append("")
    if not protocol_output.integration_stable:
        lines.append("> Note: oscillator integration flagged instability. Treat protocol as approximate guidance.")
        lines.append("")
    lines.append("## Citations")
    for c in protocol_output.citations:
        lines.append(f"- {c}")
    lines.append("")
    lines.append("---")
    lines.append("This protocol is computed from published circadian research. It is guidance, not medical advice. Consult a sleep specialist for clinical concerns.")
    return "\n".join(lines)


def _h_str(h):
    h_int = int(h) % 24
    m_int = int((h - int(h)) * 60)
    if m_int >= 60:
        h_int = (h_int + 1) % 24
        m_int -= 60
    return f"{h_int:02d}:{m_int:02d}"
