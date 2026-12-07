#undef NDEBUG
#include <cassert>
#include <cstdio>
#define nil nullptr
#define SQR(x) ((x)*(x))
struct Position {
 float x;
 Position operator-(Position other) const { return {x-other.x}; }
 float MagnitudeSqr() const { return x*x; }
};
struct CPed {
 Position position;
 bool dead=false;
 Position GetPosition() const { return position; }
 bool DyingOrDead() const { return dead; }
};
struct { Position GetPosition() const { return {0}; } } TheCamera;
const int COUNT=4;
struct { int variant; bool playing; } performers[COUNT];
CPed actors[COUNT];
CPed *GetActor(int i) { return &actors[i]; }
bool audioAttempted=false;
int audioVariant=-1, starts=0, stops=0, selected=-1;
void StartSong(int variant) { selected=variant; ++starts; }
void StopSong() { ++stops; }
#include "AudioUnderTest.inc"
int main() {
 for(int i=0;i<COUNT;i++) { performers[i]={i,true}; actors[i].position={100}; }
 UpdateAudio(false);
 assert(!audioAttempted && audioVariant==-1);
 for(int variant=0;variant<COUNT;variant++) {
  for(auto &actor:actors) actor.position={100};
  actors[variant].position={10};
  UpdateAudio(false);
  assert(audioVariant==variant && selected==variant && starts==variant+1);
  UpdateAudio(false);
  assert(starts==variant+1); // Repeated frames must not restart the music.
 }
 actors[3].dead=true;
 UpdateAudio(false);
 assert(!audioAttempted && audioVariant==-1);
 actors[0].position={10}; performers[0].variant=2;
 UpdateAudio(false);
 assert(selected==2); // Instrument follows the model variant, not the actor slot.
 performers[0].playing=false;
 UpdateAudio(false);
 assert(!audioAttempted && audioVariant==-1 && stops>=3);
 puts("PASS: four instruments, stable playback, variant changes, range, death and interruption");
}
