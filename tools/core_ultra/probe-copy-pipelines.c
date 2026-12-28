/* Original HAO CPU-only compiler probe. No queue submission or hardware access. */
#include <vulkan/vulkan.h>
#include <IOKit/IOKitLib.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static kern_return_t forbid_open(io_service_t s,task_port_t t,uint32_t k,io_connect_t*c){
 (void)s;(void)t;(void)k;(void)c;fputs("FAIL: physical IOKit client open attempted\n",stderr);abort();
}
__attribute__((used)) static struct{const void*replacement,*original;} no_hardware
__attribute__((section("__DATA,__interpose")))={(const void*)&forbid_open,(const void*)&IOServiceOpen};
#define CHECK(x) do{VkResult e=(x);if(e!=VK_SUCCESS){fprintf(stderr,"FAIL %s: %d\n",#x,e);return 1;}}while(0)
static VKAPI_ATTR VkBool32 VKAPI_CALL debug(VkDebugUtilsMessageSeverityFlagBitsEXT s,VkDebugUtilsMessageTypeFlagsEXT t,const VkDebugUtilsMessengerCallbackDataEXT*d,void*u){
 (void)s;(void)t;(void)u;fprintf(stderr,"ANV: %s\n",d->pMessage);return VK_FALSE;
}
static VkShaderModule shader(VkDevice d,const char*path){
 FILE*f=fopen(path,"rb");if(!f)abort();fseek(f,0,SEEK_END);size_t n=ftell(f);rewind(f);
 uint32_t*p=malloc(n);if(fread(p,1,n,f)!=n)abort();fclose(f);
 VkShaderModuleCreateInfo i={.sType=VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,.codeSize=n,.pCode=p};VkShaderModule m;
 if(vkCreateShaderModule(d,&i,NULL,&m))abort();free(p);return m;
}
int main(int argc,char**argv){
 if(argc!=4)return 2;
 VkApplicationInfo app={.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO,.pApplicationName="HAO CPU shader proof",.apiVersion=VK_API_VERSION_1_3};
 const char*ext=VK_EXT_DEBUG_UTILS_EXTENSION_NAME;
 VkDebugUtilsMessengerCreateInfoEXT dbg={.sType=VK_STRUCTURE_TYPE_DEBUG_UTILS_MESSENGER_CREATE_INFO_EXT,.messageSeverity=VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT|VK_DEBUG_UTILS_MESSAGE_SEVERITY_WARNING_BIT_EXT,.messageType=VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT|VK_DEBUG_UTILS_MESSAGE_TYPE_VALIDATION_BIT_EXT|VK_DEBUG_UTILS_MESSAGE_TYPE_PERFORMANCE_BIT_EXT,.pfnUserCallback=debug};
 VkInstanceCreateInfo ici={.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,.pApplicationInfo=&app,.pNext=&dbg,.enabledExtensionCount=1,.ppEnabledExtensionNames=&ext};VkInstance inst;
 CHECK(vkCreateInstance(&ici,NULL,&inst));
 PFN_vkCreateDebugUtilsMessengerEXT makeDebug=(PFN_vkCreateDebugUtilsMessengerEXT)vkGetInstanceProcAddr(inst,"vkCreateDebugUtilsMessengerEXT");
 VkDebugUtilsMessengerEXT messenger;if(makeDebug)CHECK(makeDebug(inst,&dbg,NULL,&messenger));
 uint32_t count=0;CHECK(vkEnumeratePhysicalDevices(inst,&count,NULL));
 if(count!=1){fprintf(stderr,"FAIL: expected one simulated device, found %u\n",count);return 1;}
 VkPhysicalDevice pd;CHECK(vkEnumeratePhysicalDevices(inst,&count,&pd));VkPhysicalDeviceProperties prop;vkGetPhysicalDeviceProperties(pd,&prop);
 if(prop.vendorID!=0x8086||prop.deviceID!=0x7d67){fputs("FAIL: wrong simulated PCI identity\n",stderr);return 1;}
 VkPhysicalDeviceVulkan12Features available={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES};
 VkPhysicalDeviceFeatures2 f={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2,.pNext=&available};vkGetPhysicalDeviceFeatures2(pd,&f);
 if(!available.runtimeDescriptorArray||!available.shaderInt8||!f.features.shaderSampledImageArrayDynamicIndexing)return 1;
 VkPhysicalDeviceVulkan12Features enabled={.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES,.runtimeDescriptorArray=VK_TRUE,.shaderInt8=VK_TRUE};
 VkPhysicalDeviceFeatures features={.shaderSampledImageArrayDynamicIndexing=VK_TRUE};float priority=1;
 VkDeviceQueueCreateInfo q={.sType=VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,.queueCount=1,.pQueuePriorities=&priority};
 VkDeviceCreateInfo dci={.sType=VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,.pNext=&enabled,.queueCreateInfoCount=1,.pQueueCreateInfos=&q,.pEnabledFeatures=&features};VkDevice d;
 CHECK(vkCreateDevice(pd,&dci,NULL,&d));printf("CPU model: %s 8086:%04x\n",prop.deviceName,prop.deviceID);
 VkShaderModule cm=shader(d,argv[3]);VkDescriptorSetLayoutBinding cb={.binding=0,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1,.stageFlags=VK_SHADER_STAGE_COMPUTE_BIT};
 VkDescriptorSetLayoutCreateInfo li={.sType=VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,.bindingCount=1,.pBindings=&cb};VkDescriptorSetLayout cl;
 CHECK(vkCreateDescriptorSetLayout(d,&li,NULL,&cl));VkPipelineLayoutCreateInfo pli={.sType=VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,.setLayoutCount=1,.pSetLayouts=&cl};VkPipelineLayout cpl;
 CHECK(vkCreatePipelineLayout(d,&pli,NULL,&cpl));VkComputePipelineCreateInfo ci={.sType=VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,
 .stage={.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_COMPUTE_BIT,.module=cm,.pName="main"},.layout=cpl};VkPipeline cp;
 CHECK(vkCreateComputePipelines(d,VK_NULL_HANDLE,1,&ci,NULL,&cp));puts("PASS: simulated ARL compute pipeline compiled");
 vkDestroyPipeline(d,cp,NULL);vkDestroyPipelineLayout(d,cpl,NULL);vkDestroyDescriptorSetLayout(d,cl,NULL);vkDestroyShaderModule(d,cm,NULL);
 VkDescriptorSetLayoutBinding bindings[2]={{.binding=640,.descriptorType=VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,.descriptorCount=1,.stageFlags=VK_SHADER_STAGE_FRAGMENT_BIT},
 {.binding=0,.descriptorType=VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE,.descriptorCount=131072,.stageFlags=VK_SHADER_STAGE_FRAGMENT_BIT}};
 VkDescriptorSetLayout layouts[3];
 for(unsigned i=0;i<3;i++){li.bindingCount=i==1?0:1;li.pBindings=i==0?&bindings[0]:&bindings[1];CHECK(vkCreateDescriptorSetLayout(d,&li,NULL,&layouts[i]));}
 pli.setLayoutCount=3;pli.pSetLayouts=layouts;VkPipelineLayout pl;CHECK(vkCreatePipelineLayout(d,&pli,NULL,&pl));
 VkShaderModule vs=shader(d,argv[1]),fs=shader(d,argv[2]);
 VkPipelineShaderStageCreateInfo stages[2]={{.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_VERTEX_BIT,.module=vs,.pName="main"},
 {.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,.stage=VK_SHADER_STAGE_FRAGMENT_BIT,.module=fs,.pName="main"}};
 VkPipelineVertexInputStateCreateInfo vi={.sType=VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO};
 VkPipelineInputAssemblyStateCreateInfo ia={.sType=VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO,.topology=VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST};
 VkViewport viewport={0,0,16,16,0,1};VkRect2D rect={{0,0},{16,16}};
 VkPipelineViewportStateCreateInfo vp={.sType=VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO,.viewportCount=1,.pViewports=&viewport,.scissorCount=1,.pScissors=&rect};
 VkPipelineRasterizationStateCreateInfo raster={.sType=VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO,.polygonMode=VK_POLYGON_MODE_FILL,.lineWidth=1};
 VkPipelineMultisampleStateCreateInfo ms={.sType=VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO,.rasterizationSamples=VK_SAMPLE_COUNT_1_BIT};
 VkPipelineColorBlendAttachmentState ba={.colorWriteMask=15};VkPipelineColorBlendStateCreateInfo blend={.sType=VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO,.attachmentCount=1,.pAttachments=&ba};
 VkFormat formats[2]={VK_FORMAT_B8G8R8A8_UNORM,VK_FORMAT_R16G16B16A16_SFLOAT};
 for(unsigned i=0;i<2;i++){
  VkAttachmentDescription a={.format=formats[i],.samples=VK_SAMPLE_COUNT_1_BIT,.loadOp=VK_ATTACHMENT_LOAD_OP_LOAD,.storeOp=VK_ATTACHMENT_STORE_OP_STORE,.initialLayout=VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,.finalLayout=VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL};
  VkAttachmentReference ar={0,VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL};VkSubpassDescription sub={.pipelineBindPoint=VK_PIPELINE_BIND_POINT_GRAPHICS,.colorAttachmentCount=1,.pColorAttachments=&ar};
  VkRenderPassCreateInfo ri={.sType=VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO,.attachmentCount=1,.pAttachments=&a,.subpassCount=1,.pSubpasses=&sub};VkRenderPass rp;
  CHECK(vkCreateRenderPass(d,&ri,NULL,&rp));VkGraphicsPipelineCreateInfo gi={.sType=VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO,.stageCount=2,.pStages=stages,.pVertexInputState=&vi,.pInputAssemblyState=&ia,.pViewportState=&vp,.pRasterizationState=&raster,.pMultisampleState=&ms,.pColorBlendState=&blend,.layout=pl,.renderPass=rp};VkPipeline pipeline;
  CHECK(vkCreateGraphicsPipelines(d,VK_NULL_HANDLE,1,&gi,NULL,&pipeline));printf("PASS: actual Full-Sync copy shaders compiled for %s\n",i?"RGBA16Float":"BGRA8Unorm");
  vkDestroyPipeline(d,pipeline,NULL);vkDestroyRenderPass(d,rp,NULL);
 }
 vkDestroyShaderModule(d,vs,NULL);vkDestroyShaderModule(d,fs,NULL);vkDestroyPipelineLayout(d,pl,NULL);
 for(unsigned i=0;i<3;i++)vkDestroyDescriptorSetLayout(d,layouts[i],NULL);
 vkDestroyDevice(d,NULL);vkDestroyInstance(inst,NULL);puts("PASS: CPU compiler proof only; no command submission or physical IOKit client open");return 0;
}
