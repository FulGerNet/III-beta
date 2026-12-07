// Execute production entry-door code with an absent Rhino right-hand frame.
#undef NDEBUG
#include <cassert>
#include <cstdio>
#define nil nullptr
using int32 = int;
enum eDoors {DOOR_BONNET, DOOR_BOOT, DOOR_FRONT_LEFT, DOOR_FRONT_RIGHT, DOOR_REAR_LEFT, DOOR_REAR_RIGHT};
enum {CAR_BONNET, CAR_BOOT, CAR_DOOR_LF, CAR_DOOR_RF, CAR_DOOR_LR, CAR_DOOR_RR};
enum {DOOR_STATUS_OK, DOOR_STATUS_SWINGING, DOOR_STATUS_MISSING};
enum {ATOMIC_FLAG_NOCULL=1, SOUND_CAR_DOOR_OPEN_BONNET=10, SOUND_CAR_DOOR_CLOSE_BONNET=20};
struct CVector {float x=0,y=0,z=0;};
struct RwFrame {CVector position;int visits=0;};
void RwFrameForAllObjects(RwFrame *frame, void *(*)(void*,void*), void*) {assert(frame);frame->visits++;}
RwFrame *RwFrameGetMatrix(RwFrame *frame) {assert(frame);return frame;}
struct CMatrix {
 RwFrame *frame;
 CVector position;
 explicit CMatrix(RwFrame *f):frame(f),position(f->position){}
 CVector GetPosition(){return position;}
 void SetRotate(float,float,float){}
 void Translate(CVector p){position=p;}
 void UpdateRW(){frame->position=position;frame->visits++;}
};
struct CVehicleModelInfo {
 static void *ClearAtomicFlagCB(void*,void*){return nullptr;}
 static void *SetAtomicFlagCB(void*,void*){return nullptr;}
};
struct Audio {int calls=0;void PlayOneShot(int,int,float){calls++;}} DMAudio;
struct Door {
 float m_fAngle=0;int m_nAxis=2;int opens=0;
 bool IsClosed(){return m_fAngle==0;}
 void Open(float ratio){m_fAngle=ratio;opens++;}
 float RetAngleWhenClosed(){return 0;}
};
struct DamageState {
 int status[6]={};
 int GetDoorStatus(eDoors door){return status[door];}
 void SetDoorStatus(eDoors door,int value){status[door]=value;}
};
struct CAutomobile {
 RwFrame *m_aCarNodes[6]={};Door Doors[6];DamageState Damage;
 int m_audioEntityId=0,hidden=0,shown=0;
 void HideAllComps(){hidden++;}void ShowAllComps(){shown++;}
 bool IsDoorMissing(eDoors);
 void OpenDoor(int32,eDoors,float);
 void SetDoorRotation(int32,eDoors,float);
};
#include "ProductionDoors.inc"
int main(){
 CAutomobile beta;RwFrame hatch;hatch.position={.6f,-4.7f,.35f};
 beta.m_aCarNodes[CAR_DOOR_LF]=&hatch;
 assert(beta.IsDoorMissing(DOOR_FRONT_RIGHT));
 assert(!beta.IsDoorMissing(DOOR_FRONT_LEFT));
 // Reproduce entry from the absent side, including direct callers bypassing
 // IsDoorMissing. No model access, sound or door animation may be attempted.
 beta.OpenDoor(CAR_DOOR_RF,DOOR_FRONT_RIGHT,1);
 beta.SetDoorRotation(CAR_DOOR_RF,DOOR_FRONT_RIGHT,.5f);
 assert(beta.Doors[DOOR_FRONT_RIGHT].opens==0 && DMAudio.calls==0);
 beta.OpenDoor(CAR_DOOR_LF,DOOR_FRONT_LEFT,1);
 assert(beta.Doors[DOOR_FRONT_LEFT].m_fAngle==1 && beta.hidden==1);
 assert(hatch.position.x==.6f && hatch.position.y==-4.7f && hatch.position.z==.35f);
 beta.OpenDoor(CAR_DOOR_LF,DOOR_FRONT_LEFT,0);
 assert(beta.shown==1 && DMAudio.calls==2);
 // Retail nodes and detached doors retain their ordinary behavior.
 CAutomobile retail;RwFrame frames[6];
 for(int i=0;i<6;i++)retail.m_aCarNodes[i]=&frames[i];
 for(int i=0;i<6;i++)assert(!retail.IsDoorMissing(eDoors(i)));
 retail.Damage.SetDoorStatus(DOOR_FRONT_RIGHT,DOOR_STATUS_MISSING);
 assert(retail.IsDoorMissing(DOOR_FRONT_RIGHT));
 assert(!retail.IsDoorMissing(DOOR_FRONT_LEFT));
 puts("PASS: beta Rhino missing-door entry is safe; existing hatch animates; retail doors preserved.");
}
