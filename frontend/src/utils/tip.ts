import { useUIStore } from '@/stores/uiStore';
import type { TipOptions } from '@/stores/uiStore';

/**
 * 显示全局提示信息
 * @param options 提示配置
 */
export const showTip = (options: TipOptions) => {
  const { showTip } = useUIStore.getState();
  showTip(options);
};

/**
 * 显示成功提示
 * @param message 消息内容
 * @param duration 持续时间（毫秒），默认 3000
 */
export const showSuccess = (message: string, duration = 3000) => {
  showTip({ message, type: 'success', duration });
};

/**
 * 显示错误提示
 * @param message 消息内容
 * @param duration 持续时间（毫秒），默认 3000
 */
export const showError = (message: string, duration = 3000) => {
  showTip({ message, type: 'error', duration });
};

/**
 * 显示警告提示
 * @param message 消息内容
 * @param duration 持续时间（毫秒），默认 3000
 */
export const showWarning = (message: string, duration = 3000) => {
  showTip({ message, type: 'warning', duration });
};

/**
 * 显示信息提示
 * @param message 消息内容
 * @param duration 持续时间（毫秒），默认 3000
 */
export const showInfo = (message: string, duration = 3000) => {
  showTip({ message, type: 'info', duration });
};

/**
 * 隐藏当前提示
 */
export const hideTip = () => {
  const { hideTip } = useUIStore.getState();
  hideTip();
};
