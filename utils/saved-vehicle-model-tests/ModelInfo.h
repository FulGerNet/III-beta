#pragma once
#include <cassert>
#include <cstdlib>
using int32 = int;
constexpr int MODELINFOSIZE = 5500;
enum { MITYPE_SIMPLE, MITYPE_VEHICLE };
enum { VEHICLE_TYPE_CAR, VEHICLE_TYPE_BOAT, VEHICLE_TYPE_PLANE };
struct CBaseModelInfo {
 int type;
 int GetModelType() const { return type; }
};
struct CVehicleModelInfo : CBaseModelInfo { int m_vehicleType; };
struct CModelInfo {
 static CBaseModelInfo *models[MODELINFOSIZE];
 static CBaseModelInfo *GetModelInfo(int index) {
  if(index<0 || index>=MODELINFOSIZE)std::abort();
  return models[index];
 }
};
