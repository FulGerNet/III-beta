#pragma once
#include "ModelInfo.h"
#include "ModelIndices.h"

// Package removal must not make an older save request an undefined model.
// Keep the saved pool slot and state, using a retail vehicle when unavailable.
inline int32 Re3SavedVehicleModel(int32 model, bool boat)
{
	if (model >= 0 && model < MODELINFOSIZE) {
		CBaseModelInfo *info = CModelInfo::GetModelInfo(model);
		if (info && info->GetModelType() == MITYPE_VEHICLE &&
		    (static_cast<CVehicleModelInfo *>(info)->m_vehicleType == VEHICLE_TYPE_BOAT) == boat)
			return model;
	}
	return boat ? MI_SPEEDER : MI_IDAHO;
}
