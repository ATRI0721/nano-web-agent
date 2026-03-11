import { useEffect, useRef } from 'react';
import { toast } from 'sonner';
import { useUIStore } from '@/stores/uiStore';

export const GlobalTip = () => {
  const { currentTip } = useUIStore();
  const toastIdRef = useRef<string | number | null>(null);

  useEffect(() => {
    if (currentTip) {
      // 清除之前的 toast
      if (toastIdRef.current) {
        toast.dismiss(toastIdRef.current);
      }

      // 根据 type 显示不同类型的 toast
      const { message, type = 'info', duration = 3000 } = currentTip;

      switch (type) {
        case 'success':
          toastIdRef.current = toast.success(message, {
            duration,
          });
          break;
        case 'error':
          toastIdRef.current = toast.error(message, {
            duration,
          });
          break;
        case 'warning':
          toastIdRef.current = toast.warning(message, {
            duration,
          });
          break;
        case 'info':
        default:
          toastIdRef.current = toast.info(message, {
            duration,
          });
          break;
      }

      // 自动隐藏 tip
      const timer = setTimeout(() => {
        const { hideTip } = useUIStore.getState();
        hideTip();
      }, duration);

      return () => clearTimeout(timer);
    }
  }, [currentTip]);

  return null;
};
