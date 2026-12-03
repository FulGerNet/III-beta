#pragma once
#include <cstdio>
constexpr int NUM_GARAGES = 32, NUM_GARAGE_STORED_CARS = 6, TOTAL_COLLECTCARS_GARAGES = 3;
constexpr int AUDIOTYPE_GARAGE = 1, TRUE = 1, GARAGE_CRUSHER = 16;
constexpr float CRUSHER_GARAGE_X1=1135.5f, CRUSHER_GARAGE_Y1=57, CRUSHER_GARAGE_Z1=-1;
constexpr float CRUSHER_GARAGE_X2=1149.5f, CRUSHER_GARAGE_Y2=63.7f, CRUSHER_GARAGE_Z2=3.5f, TWOPI=6.2831853f;
namespace BetaMultiplayer {
 inline int map = -1;
 inline bool IsActive() { return map >= 0; }
}
struct CVector { float x=0,y=0,z=0; CVector()=default; CVector(float a,float b,float c):x(a),y(b),z(c){} };
struct Matrix {
 CVector position;
 int rotations=0, updates=0;
 void SetRotateXOnly(float) { rotations++; }
 void UpdateRW() { updates++; }
 CVector &GetPosition() { return position; }
};
struct CEntity {
 Matrix matrix;
 int frames=0;
 Matrix &GetMatrix() { return matrix; }
 void UpdateRwFrame() { frames++; }
};
struct CGarage {
 unsigned char m_eGarageType=0;
 CEntity *m_pDoor1=nullptr, *m_pDoor2=nullptr;
 float m_fDoorPos=0;
 void RefreshDoorPointers(bool) {}
 void UpdateCrusherAngle();
 void UpdateCrusherShake(float X,float Y);
};
struct StoredCar { int model=99; void Init(){model=0;} };
struct Audio {
 int CreateEntity(int,void*) { return 7; }
 void SetEntityStatus(int,bool) {}
};
inline Audio DMAudio;
inline int hGarages=-1;
class CGarages {
public:
 inline static int CrushedCarId, NumGarages, MessageEndTime, MessageStartTime, CarsCollected, BankVansCollected, PoliceCarsCollected, LastTimeHelpMessage;
 inline static bool PlayerInGarage, BombsAreFree, RespraysAreFree;
 inline static int CarTypesCollected[TOTAL_COLLECTCARS_GARAGES];
 inline static StoredCar aCarsInSafeHouse1[NUM_GARAGE_STORED_CARS], aCarsInSafeHouse2[NUM_GARAGE_STORED_CARS], aCarsInSafeHouse3[NUM_GARAGE_STORED_CARS];
 inline static CGarage aGarages[NUM_GARAGES];
 inline static int crusherCreations=0;
 static void Init();
 static void AddOne(CVector,CVector,int,int) { crusherCreations++; NumGarages++; }
};
