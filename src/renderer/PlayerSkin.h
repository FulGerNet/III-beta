#pragma once

#define DEFAULT_SKIN_NAME "$$\"\""

class CPlayerSkin
{
	static int m_txdSlot;
public:
	static void Initialise();
	static void Shutdown();
	static RwTexture *GetSkinTexture(const char *texName);
	static void BeginFrontendSkinEdit();
	static void EndFrontendSkinEdit();
	static void RenderFrontendSkinEdit();
#if defined(_WIN32) && defined(RW_D3D9) && defined(LIBRW)
	static bool IsAlphaAvailable();
	static bool IsAlphaSelected();
	static bool IsAlphaActive();
	static bool SetAlphaSelected(bool alpha);
	static void LoadSelectedModel();
#endif
};
