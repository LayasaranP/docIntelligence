import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from './axiosInstance';


const getAPI = async (endpoint) => {
  const response = await api.get(endpoint);
  return response.data;
};

const postAPI = async ({ endpoint, data }) => {
  const response = await api.post(endpoint, data);
  return response.data;
};

const deleteAPI = async ({ endpoint }) => {
  const response = await api.delete(endpoint);
  return response.data;
};


export const useGetData = (endpoint) => {
  return useQuery({
    queryKey: ['Data', endpoint],
    queryFn: () => getAPI(endpoint)
  });
};


export const usePostData = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: postAPI,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['Data'] });
    }
  });
};


export const useDeleteData = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteAPI,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['Data'] });
    }
  });
};
