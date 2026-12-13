// Claude (Anthropic), 2026-12-13 (Build 151, John / Req & Spec AC-02b): when the microphone is denied, recording does not
// start and the app explains how to allow access, with a button to the app's settings or a way back to the presentation.
import * as RN from 'react-native';

export const MIC_DENIED = 'Microphone permission was denied.';
export const MIC_DENIED_HELP = 'Microphone access is off. Allow it in Settings to record.';

export function isMicDenied(error: unknown) {
  return error instanceof Error && error.message === MIC_DENIED;
}

/** Explains how to allow the microphone and offers Open settings or Back to presentation. */
export function showMicDenied(ui: (text: string) => string) {
  RN.Alert?.alert?.(ui('Microphone access is off'),
    ui('OutLoud needs the microphone to record. Tap Open settings, then Permissions → Microphone → Allow. Or go back to your presentation.'),
    [{ text: ui('Back to presentation'), style: 'cancel' },
     { text: ui('Open settings'), onPress: () => { void RN.Linking?.openSettings?.().catch(() => undefined); } }]);
}
