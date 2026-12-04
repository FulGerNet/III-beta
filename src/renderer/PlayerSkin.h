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
	static bool IsBetaAvailable();
	static int GetSelectedSkin();
	static bool IsCustomActive();
	static bool IsBetaActive();
	static bool SetSelectedSkin(int skin);
	static void LoadSelectedModel();
#endif
};
