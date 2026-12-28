#import <Metal/Metal.h>
#include <IOKit/IOKitLib.h>
BOOL HAOWTLBuildAllowed(void);
BOOL HAOWTLServiceAllowed(io_service_t);
BOOL HAOWTLDeviceAllowed(id<MTLDevice>);
id<MTLDevice> HAOWTLCopyDevice(void) NS_RETURNS_RETAINED;
