#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>

namespace BetaPedCatalog {
enum SpawnCategory { COMMON_PEDS, STORY_PEDS, EXTRA_PEDS };
inline SpawnCategory CategoryFor(int model, int lastCommonModel, bool storyModel, bool playerModel) {
 if (storyModel || playerModel) return STORY_PEDS;
 return model > lastCommonModel ? EXTRA_PEDS : COMMON_PEDS;
}
inline uint32_t Word(const uint8_t *p) { uint32_t value; std::memcpy(&value,p,4); return value; }
inline bool SameName(const uint8_t *p,size_t size,const char *name) {
 size_t n=std::strlen(name);if(size<n)return false;
 for(size_t i=0;i<n;i++) { unsigned c=p[i];if(c>='A'&&c<='Z')c+='a'-'A';if(c!=(unsigned char)name[i])return false; }
 return size==n || p[n]==0;
}
// Read only frame metadata: no TXD, render instance or mission slot is needed.
// A complete native pedestrian contains all sixteen animated body nodes (and optional LOD frames).
inline bool IsPedClump(const uint8_t *data,size_t size) {
 if(size<12 || Word(data)!=16 || Word(data+4)>size-12)return false;
 const char *names[]={"swaist","smid","storso","shead","supperarml","slowerarml","slhand",
  "supperarmr","slowerarmr","srhand","supperlegl","slowerlegl","sfootl","supperlegr","slowerlegr","sfootr"};
 size_t end=12+Word(data+4);
 for(size_t p=12;p+12<=end;) {
  uint32_t kind=Word(data+p),length=Word(data+p+4);if(length>end-p-12)return false;
  if(kind==14) {
   size_t f=p+12,limit=f+length;
   if(f+16>limit || Word(data+f)!=1)return false;
   uint32_t structure=Word(data+f+4),count=Word(data+f+12);
   if((count<17 || count>64) || structure!=4+count*56 || structure>limit-f-12)return false;
   f+=12+structure;uint32_t seen=0;
   for(uint32_t i=0;i<count;i++) {
    if(f+12>limit || Word(data+f)!=3)return false;
    uint32_t ext=Word(data+f+4);if(ext>limit-f-12)return false;
    size_t stop=f+12+ext;
    for(size_t q=f+12;q+12<=stop;) {
     uint32_t plugin=Word(data+q),n=Word(data+q+4);if(n>stop-q-12)return false;
     if(plugin==0x253f2fe)for(unsigned j=0;j<16;j++)if(SameName(data+q+12,n,names[j]))seen|=1u<<j;
     q+=12+n;
    }
    f=stop;
   }
   return seen==0xffff;
  }
  p+=12+length;
 }
 return false;
}
}
